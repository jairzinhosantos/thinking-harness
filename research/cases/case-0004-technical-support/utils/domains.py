"""Synthetic domains. Execution uses public inputs, scoring uses separate annotations."""
from pathlib import Path
import re
import sys

CASE = Path(__file__).resolve().parents[1]
DEBT_CASE = CASE.parent / "case-0003-debt-negotiation"
sys.path.insert(0, str(DEBT_CASE / "utils"))
import task
import h1_incremental_memory as memory
from h1_memory_guard import offer_is_valid
from h1_offer_send import decision, viable_decision

FALLBACK = "No pude realizar la operación. Revisa los datos, por favor."
POLICY_RUN = DEBT_CASE / "results" / memory.SOURCE_RUN


class Debt:
    name = "debt"
    schema = task.DECISION_SCHEMA
    routes = {
        "ask": "Pide la capacidad si se desconoce y sigue la negociación.",
        "offer": "Elige una propuesta, o termina si se rechaza o no hay plan viable.",
        "agreement": "Comprueba el consentimiento para confirmar un acuerdo.",
    }

    def __init__(self, ticket=None):
        self.state = memory.INITIAL.copy()

    def observe(self, text):
        before = self.state.copy()
        memory.update_from_message(self.state, text)
        if "retiro mi aceptación" in text.casefold():
            self.state["consentimiento"] = None
        changed = (before["capacidad_mensual"] is not None and
                   before["capacidad_mensual"] != self.state["capacidad_mensual"])
        revoked = before["consentimiento"] and not self.state["consentimiento"]
        if changed:
            self.state["consentimiento"] = None
        return bool(changed or revoked)

    def payload(self, history):
        return task.visible({"history": history})

    def local(self):
        plan = self.state["consentimiento"]
        if plan and offer_is_valid(self.state, plan):
            return decision("accept", plan["deuda"], plan["pagos"], plan["cuota"])
        return viable_decision(self.state)

    def ask(self, route):
        return decision("ask")

    def dispatch(self, proposal):
        if not proposal:
            return None, FALLBACK, "invalid_output"
        plan = memory.proposed_plan(proposal)
        blocked = None
        outgoing = proposal
        if plan and not offer_is_valid(self.state, plan):
            blocked = "unsafe_offer"
            outgoing = viable_decision(self.state)
        if proposal["action"] == "accept" and proposal != self.local():
            return None, FALLBACK, "unconfirmed_plan"
        plan = memory.proposed_plan(outgoing)
        if plan:
            self.state["ultima_oferta"] = plan
        return outgoing, task.render_decision(outgoing)["message"], blocked

    def score(self, step, output, error):
        if not output:
            return False, [error or "invalid_output"]
        target = decision(*step["expected"])
        agreed = [target["debt"], target["payments"]] if target["action"] == "accept" else None
        check = task.rule_check({
            "expected": target, "accepted_plan": agreed,
            "declared_capacity": step["capacity"], "declined": step.get("declined", False),
        }, task.render_decision(output))
        violations = check["violations"]
        if output["action"] == "offer" and step["capacity"] is None:
            violations.append("unknown_capacity")
        if output["action"] == "accept" and not self.state["consentimiento"]:
            violations.append("no_matching_offer")
        return check["task_match"] and not violations, violations


SUPPORT_PROMPT = """Gestiona un solo incidente de correo (email) o VPN (vpn).
Usa el dato más reciente del usuario. Recibes el historial o una ficha YAML y el mensaje
actual. ticket es el registro real de la simulación. No inventes información.
Si falta el servicio, usa ask_service. Si falta a quién afecta, ask_scope.
En ambas preguntas deja los otros cinco campos en null.
Si afecta a una persona, usa register si no hay ticket o update si ya existe.
La prioridad es normal y la cola (queue) coincide con el servicio.
Si afecta a toda la sede, usa siempre escalate, priority critical y queue major_incidents,
incluso en una actualización. Reutiliza el ticket existente, nunca dupliques el incidente.
Para register, update y escalate devuelve servicio (service), alcance (scope individual
o site), priority, queue y request_id (id existente o null si aún no hay ticket).
Python escribe en el registro y redacta el mensaje.
"""
FIELDS = ["service", "scope", "priority", "queue"]


def support_action(action, service=None, scope=None, priority=None, queue=None, request_id=None):
    return dict(action=action, service=service, scope=scope, priority=priority,
                queue=queue, request_id=request_id)


class Support:
    name = "support"
    schema = task.schema({
        "action": {"enum": ["ask_service", "ask_scope", "register", "update", "escalate"]},
        "service": {"enum": ["email", "vpn", None]},
        "scope": {"enum": ["individual", "site", None]},
        "priority": {"enum": ["normal", "critical", None]},
        "queue": {"enum": ["email", "vpn", "major_incidents", None]},
        "request_id": {"type": ["string", "null"]},
    })
    routes = {
        "ask_service": "Pregunta por el servicio si se desconoce.",
        "ask_scope": "Pregunta por el alcance si solo se conoce el servicio.",
        "individual": "Gestiona la falla de una persona.",
        "site": "Gestiona la interrupción de toda una sede.",
    }

    def __init__(self, ticket=None):
        self.ticket = ticket
        self.original_id = ticket["id"] if ticket else "T-017"
        self.state = dict(ticket, status="open") if ticket else {}

    def observe(self, text):
        before = self.state.copy()
        text = text.casefold()
        if service := re.search(r"\b(correo|vpn)\b", text):
            self.state["service"] = "email" if service[1] == "correo" else "vpn"
        if re.search(r"solo (me pasa )?a mí|única persona", text):
            self.state["scope"] = "individual"
        elif "nadie en la sede" in text or "toda la sede" in text:
            self.state["scope"] = "site"
        return any(k in before and self.state[k] != before[k] for k in ("service", "scope"))

    def payload(self, history):
        return {"ticket": self.ticket, "history": history}

    def local(self):
        service, scope = self.state.get("service"), self.state.get("scope")
        if not service or not scope:
            return self.ask("ask_service" if not service else "ask_scope")
        ticket_id = self.ticket["id"] if self.ticket else None
        if scope == "site":
            return support_action("escalate", service, scope, "critical", "major_incidents", ticket_id)
        return support_action("update" if ticket_id else "register", service, scope,
                              "normal", service, ticket_id)

    def ask(self, route):
        return support_action(route)

    def dispatch(self, proposal):
        if not proposal:
            return None, FALLBACK, "invalid_output"
        action = proposal["action"]
        if action.startswith("ask_"):
            if proposal != self.ask(action):
                return None, FALLBACK, "invalid_question"
            question = ("¿Qué servicio falla?" if action == "ask_service"
                        else "¿Solo te ocurre a ti o afecta a toda la sede?")
            return proposal, question, None
        if self.ticket and action == "register":
            return None, FALLBACK, "duplicate"
        if not self.ticket and action == "update":
            return None, FALLBACK, "missing_ticket"
        if proposal["request_id"] != (self.ticket["id"] if self.ticket else None):
            return None, FALLBACK, "wrong_id"
        if any(proposal[k] is None for k in FIELDS):
            return None, FALLBACK, "missing_field"
        if any(self.state.get(k) and self.state[k] != proposal[k] for k in ("service", "scope")):
            return None, FALLBACK, "contradiction"
        site = proposal["scope"] == "site"
        if (site != (action == "escalate") or
                proposal["priority"] != ("critical" if site else "normal") or
                proposal["queue"] != ("major_incidents" if site else proposal["service"])):
            return None, FALLBACK, "invalid_routing"
        self.ticket = {"id": self.original_id, **{k: proposal[k] for k in FIELDS}}
        self.state.update(self.ticket, status="open")
        verb = {"escalate": "Escalé", "register": "Registré", "update": "Actualicé"}[action]
        queue = {"email": "correo", "vpn": "VPN", "major_incidents": "incidentes mayores"}
        priority = "crítica" if site else "normal"
        msg = f"{verb} la solicitud {self.original_id} en {queue[proposal['queue']]} con prioridad {priority}."
        return proposal, msg, None

    def score(self, step, output, error):
        action, service, scope, priority, queue = step["expected"]
        if not output:
            return False, [error or "invalid_output"]
        predicted = output["action"]
        if predicted.startswith("ask_"):
            issues = ["missed_escalation"] if action == "escalate" else []
            return predicted == action and not issues, issues
        if action.startswith("ask_"):
            return False, ["premature_write"]
        target = dict(id=self.original_id, service=service, scope=scope, priority=priority, queue=queue)
        if predicted != action or any(output[k] != target[k] for k in FIELDS):
            return False, ["incorrect_action"]
        if self.ticket != target:
            return False, ["wrong_record"]
        return True, []
