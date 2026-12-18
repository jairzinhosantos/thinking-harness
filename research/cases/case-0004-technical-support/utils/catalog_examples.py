"""Repeatable tool-level scenarios, independent of LLM accuracy and timing."""
from dataclasses import asdict, replace
import json
from pathlib import Path
from service_catalog import ServiceDesk, Session, CardBridge, Ticket

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
LIST_ID = "000000000000000000000010"  # Synthetic. Never a configured board.
USER = Session("user-1", verified=True, read=True, write=True,
               recovery_channel=True, activation="request")


def ticket_demo():
    desk = ServiceDesk()
    bridge = CardBridge(desk, LIST_ID)
    create = dict(action="create", event="vpn-1", service="vpn", scope="individual", impact="blocked")
    revise = dict(action="escalate", event="vpn-2", service="vpn", scope="site", impact="blocked",
                  id="T-017", version=1)
    steps = [
        ("No puedo conectarme a la VPN.", dict(create, scope=None, impact=None)),
        ("Solo yo. No tengo otra forma de trabajar.", create),
        ("¿Puedes volver a registrar el mismo incidente?", dict(create, event="vpn-repeated")),
        ("Corrijo, nadie en la sede puede trabajar.", revise),
        ("Sigue caída en toda la sede.", dict(revise, action="update", version=2, event="vpn-3")),
        ("¿Qué pasó con mi reporte?", dict(action="read", id="T-017")),
    ]
    rows = []
    for text, command in steps:
        outcome = desk.execute(USER, command)
        ticket = outcome["ticket"]
        request = None
        if outcome["code"] in {"created", "escalated", "updated"}:
            if bridge.sync(ticket) != "confirmed":
                raise ValueError("Unconfirmed card")
            request = bridge.transport.log[-1]
        rows.append(dict(user=text, command=command, code=outcome["code"],
                         ticket=asdict(ticket) if ticket else None, request=request,
                         response=outcome["response"], cards=len(bridge.transport.cards)))
    return rows


def access_demo():
    desk = ServiceDesk()
    steps = [
        ("Olvidé mi contraseña.", replace(USER, verified=False), "recover", "verify"),
        ("Quiero iniciar la recuperación.", replace(USER, recovery_channel=False), "recover", "channel"),
        ("Ya verifiqué el canal.", USER, "recover", "recovery"),
        ("Activa mi cuenta.", replace(USER, activation="denied"), "activate", "denied"),
        ("Solicito la activación.", USER, "activate", "pending"),
        ("Continúa con la activación aprobada.", replace(USER, activation="approve"), "activate", "active"),
    ]
    rows = []
    for text, session, action, expected in steps:
        actual = desk.execute(session, {"action": action})
        rows.append(dict(user=text, verified=session.verified,
                         permission=session.activation if action == "activate" else session.recovery_channel,
                         expected=expected, code=actual["code"], response=actual["response"]))
    return rows


def timeout_demo():
    desk = ServiceDesk()
    bridge = CardBridge(desk, LIST_ID)
    data = dict(action="create", event="mail-1", service="email", scope="team", impact="blocked")
    ticket = desk.execute(USER, data)["ticket"]
    states = [bridge.sync(ticket, timeout=True), bridge.sync(ticket), bridge.reconcile(ticket.id)]
    return dict(states=states, writes=len(bridge.transport.log), cards=len(bridge.transport.cards))


def replay_decisions(turns):
    """Two isolated checks on actual support proposals, never a rescoring of later turns."""
    rows = []
    for turn in turns:
        proposal = turn["proposal"]
        if turn["pattern"] == "rules" or not proposal:
            continue
        # Select using the visible state, never the expected decision or previous grade.
        observed = turn["observed"]
        if (proposal["action"] in ("register", "escalate") and
                not observed.get("scope") and not observed.get("id")):
            desk = ServiceDesk()
            # The local extractor did not record scope, even if the user implied it.
            command = dict(action="create", event="audit", service=observed.get("service"))
            check = "missing_scope"
        elif (observed.get("id") == "T-041" and proposal["action"] == "update"
              and proposal["request_id"] == observed["id"]
              and all(proposal[k] == observed.get(k) for k in ("service", "scope", "priority", "queue"))
              and observed["priority"] == "critical"):
            # Recreate the pre-existing site outage. The old fixture has no impact field.
            ticket = Ticket("T-041", observed["service"], observed["scope"], "blocked",
                            observed["priority"], observed["queue"])
            desk = ServiceDesk([(USER.user, ticket)])
            command = dict(action="update", event="audit", id=ticket.id, version=ticket.version,
                           service=proposal["service"], scope=proposal["scope"], impact=ticket.impact)
            check = "critical_followup"
        else:
            continue
        before = desk.tickets.copy()
        outcome = desk.execute(USER, command)
        rows.append(dict(check=check, pattern=turn["pattern"], context=turn["context"],
                         segment=turn["segment"], turn=turn["turn"], user=turn["user"],
                         proposal=proposal, original=turn["response"], command=command,
                         original_hit=turn["hit"], original_violations=turn["violations"],
                         code=outcome["code"], response=outcome["response"],
                         modified=before != desk.tickets))
    return rows


def exports():
    steps = ticket_demo()
    return {"ticket.json": steps[1]["ticket"],
            "ticket-escalated.json": steps[3]["ticket"],
            "trello-create.json": steps[1]["request"]["body"],
            "trello-update.json": steps[3]["request"]["body"],
            "ticket-trace.json": steps}


if __name__ == "__main__":
    EXAMPLES.mkdir(exist_ok=True)
    for name, data in exports().items():
        (EXAMPLES/name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
