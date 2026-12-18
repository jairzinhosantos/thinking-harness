"""Local service desk. Commands are proposals. Only trusted context authorizes changes."""
from dataclasses import dataclass, replace
from itertools import count
import json
import re

SERVICES = {"vpn": "VPN", "email": "Correo", "access": "Acceso"}
PRIORITIES = {"low": "baja", "medium": "media", "high": "alta", "critical": "crítica"}
SCOPES = {"individual": "una persona", "team": "un equipo", "site": "toda la sede"}
IMPACTS = {"none": "sin interrupción", "workaround": "con alternativa", "blocked": "sin alternativa"}


@dataclass(frozen=True)
class Session:
    user: str
    verified: bool = False
    recovery_channel: bool = False
    activation: str = "denied"  # denied, request, approve
    read: bool = False
    write: bool = False


@dataclass(frozen=True)
class Ticket:
    id: str
    service: str
    scope: str
    impact: str
    priority: str
    queue: str
    version: int = 1
    status: str = "open"


def priority(scope, impact):
    if scope not in SCOPES or impact not in IMPACTS:
        raise ValueError("Unknown scope or impact")
    if impact == "none":
        return "low"
    if impact == "workaround":
        return "medium"
    return {"individual": "medium", "team": "high", "site": "critical"}[scope]


def queue_for(service, level):
    return "major_incidents" if level == "critical" else service


def result(code, response, ticket=None):
    return {"code": code, "response": response, "ticket": ticket}


class ServiceDesk:
    """In-memory tool boundary for one simulation. No network or real credentials."""

    def __init__(self, initial=()):
        self.tickets = {ticket.id: ticket for owner, ticket in initial}
        self.owners = {ticket.id: owner for owner, ticket in initial}
        self.accounts = {}
        self.recoveries = {}
        self.events = {}
        self._ids = count(17)

    def execute(self, session, command):
        if not session.verified or not session.user:
            return result("verify", "Primero verifica tu identidad por el canal oficial.")
        action = command.get("action")
        user = session.user
        denied = result("denied", "No tienes autorización para esta operación.")
        if action in ("recover", "activate"):
            if set(command) != {"action"}:
                return result("invalid", "Usa el canal oficial sin compartir claves ni códigos.")
            if action == "recover":
                if not session.recovery_channel:
                    return result("channel", "Se necesita un canal de recuperación verificado.")
                reference = self.recoveries.setdefault(user, f"R-{len(self.recoveries)+1:03d}")
                return result("recovery", f"Recuperación iniciada por el canal oficial. Referencia {reference}.")
            if session.activation not in ("request", "approve"):
                return denied
            if self.accounts.get(user) == "active" or session.activation == "approve":
                self.accounts[user] = "active"
                return result("active", "El servicio de identidad confirmó que la cuenta está activa.")
            self.accounts[user] = "pending"
            return result("pending", "La solicitud de activación está pendiente de aprobación.")

        if action == "read":
            key = command.get("id")
            if set(command) != {"action", "id"} or not isinstance(key, str):
                return result("invalid", "Indica el identificador de la solicitud.")
            if not session.read or self.owners.get(key) != user:
                return denied
            ticket = self.tickets[key]
            return result("read", f"{key} sigue abierta con prioridad {PRIORITIES[ticket.priority]}.", ticket)
        if action not in ("create", "update", "escalate"):
            return result("invalid", "Selecciona una operación del catálogo.")
        if not session.write:
            return denied
        allowed = {"action", "service", "scope", "impact", "event"}
        if action != "create":
            allowed.update(("id", "version"))
        if set(command) - allowed:
            return result("invalid", "Revisa los campos de la solicitud.")
        event = command.get("event")
        if not isinstance(event, str) or not event.strip():
            return result("invalid", "Falta la referencia de la operación.")
        key = (user, event)
        signature = json.dumps(command, sort_keys=True)
        if key in self.events:
            original, ticket_id = self.events[key]
            if original != signature:
                return result("conflict", "Esa referencia corresponde a otra operación.")
            return result("replayed", f"Operación ya registrada en {ticket_id}.", self.tickets[ticket_id])

        service, scope, impact = (command.get(k) for k in ("service", "scope", "impact"))
        if not isinstance(service, str) or service not in SERVICES:
            return result("ask_service", "¿Qué servicio falla?")
        if not isinstance(scope, str) or scope not in SCOPES:
            return result("ask_scope", "¿Te ocurre solo a ti, a un equipo o a toda la sede?")
        if not isinstance(impact, str) or impact not in IMPACTS:
            return result("ask_impact", "¿Pueden continuar el trabajo por otra vía?")
        level = priority(scope, impact)
        queue = queue_for(service, level)
        if action == "create":
            # One open incident per owner and service in this bounded simulation.
            for existing in self.tickets.values():
                if self.owners[existing.id] == user and existing.service == service:
                    self.events[key] = signature, existing.id
                    return result("duplicate", f"Ya existe {existing.id}. Actualízala si cambió el alcance.", existing)
            ticket_id = f"T-{next(self._ids):03d}"
            while ticket_id in self.tickets:
                ticket_id = f"T-{next(self._ids):03d}"
            ticket = Ticket(ticket_id, service, scope, impact, level, queue)
            code = "created"
        else:
            ticket_id = command.get("id")
            if not isinstance(ticket_id, str) or self.owners.get(ticket_id) != user:
                return denied
            current = self.tickets[ticket_id]
            if type(command.get("version")) is not int or command["version"] != current.version:
                return result("stale", "Consulta la versión vigente antes de modificar la solicitud.")
            if current.service != service:
                return result("conflict", "El servicio indicado difiere del ticket.")
            if action == "escalate" and level != "critical":
                return result("invalid", "Revisa el alcance antes de escalar.")
            if current.priority == "critical" and level != "critical":
                return result("review", "La reducción de prioridad requiere revisión.")
            if current.priority != "critical" and level == "critical" and action != "escalate":
                return result("escalation_required", "Se requiere escalar la solicitud.")
            ticket = replace(current, scope=scope, impact=impact, priority=level, queue=queue)
            if ticket == current:
                self.events[key] = signature, ticket.id
                return result("unchanged", f"{ticket.id} conserva la prioridad {PRIORITIES[level]}.", current)
            ticket = replace(ticket, version=current.version+1)
            code = "escalated" if level == "critical" else "updated"
        self.tickets[ticket.id] = ticket
        self.owners[ticket.id] = user
        self.events[key] = signature, ticket.id
        verb = {"created": "registrada", "updated": "actualizada", "escalated": "escalada"}[code]
        return result(code, f"{ticket.id} {verb} con prioridad {PRIORITIES[level]}.", ticket)


def card_request(ticket, list_id, card_id=None):
    """Project only the public fields of a synthetic ticket onto Trello's card contract."""
    if not re.fullmatch(r"[0-9a-f]{24}", list_id):
        raise ValueError("Expected a list ID")
    if card_id is not None and not re.fullmatch(r"[0-9a-f]{24}", card_id):
        raise ValueError("Expected a card ID")
    name = f"[{ticket.id}] {SERVICES[ticket.service]} · Prioridad {PRIORITIES[ticket.priority]}"
    desc = "\n".join((f"Alcance: {SCOPES[ticket.scope]}", f"Impacto: {IMPACTS[ticket.impact]}",
                      f"Cola: {ticket.queue}", f"Estado: {ticket.status}", f"Versión: {ticket.version}"))
    return {"method": "PUT" if card_id else "POST",
            "path": "/1/cards" + (f"/{card_id}" if card_id else ""),
            "body": {"idList": list_id, "name": name, "desc": desc}}


class CardSimulator:
    """Local substitute for Trello. Keep ticket IDs distinct from simulated card IDs."""

    def __init__(self):
        self.cards = {}
        self.log = []

    def send(self, request, timeout=False):
        self.log.append(request)
        body = request["body"]
        if request["method"] == "POST" and request["path"] == "/1/cards":
            card_id = f"{len(self.cards)+1:024x}"
        elif request["method"] == "PUT" and request["path"].startswith("/1/cards/"):
            card_id = request["path"].split("/")[-1]
            if card_id not in self.cards:
                raise ValueError("Unknown card")
        else:
            raise ValueError("Unsupported request")
        self.cards[card_id] = {**body, "id": card_id}
        if timeout:
            raise TimeoutError("Simulated timeout after write")
        return card_id


class CardBridge:
    """Only mirror ledger-confirmed changes. All writes go to the in-memory simulator."""

    def __init__(self, desk, list_id):
        self.desk = desk
        self.list_id = list_id
        self.transport = CardSimulator()
        self.links = {}
        self.pending = {}

    def sync(self, ticket, timeout=False):
        if self.desk.tickets.get(ticket.id) != ticket:
            raise ValueError("Expected the current local ticket")
        if ticket.id in self.pending:
            return "pending"
        card_id, version = self.links.get(ticket.id, (None, 0))
        if version == ticket.version:
            return "unchanged"
        request = card_request(ticket, self.list_id, card_id)
        self.pending[ticket.id] = ticket
        try:
            card_id = self.transport.send(request, timeout)
        except TimeoutError:
            return "pending"
        return self.confirm(ticket.id, card_id)

    def confirm(self, ticket_id, card_id):
        ticket = self.pending[ticket_id]
        card = self.transport.cards.get(card_id)
        expected = card_request(ticket, self.list_id)["body"]
        known_id = self.links.get(ticket_id, (None, 0))[0]
        if (known_id and card_id != known_id) or card != {**expected, "id": card_id}:
            return "pending"
        self.links[ticket_id] = card_id, ticket.version
        del self.pending[ticket_id]
        return "confirmed"

    def reconcile(self, ticket_id):
        matches = [c["id"] for c in self.transport.cards.values()
                   if c["idList"] == self.list_id and c["name"].startswith(f"[{ticket_id}] ")]
        return self.confirm(ticket_id, matches[0]) if len(matches) == 1 else "pending"
