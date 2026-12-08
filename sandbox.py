"""One isolated analytics workspace per execution."""
from copy import deepcopy

TOOLS = {"lookup", "authorize", "grant", "revoke", "verify"}
WRITES = {"grant", "revoke"}
FAULTS = {"timeout", "rate_limit", "malformed", "lost"}


def valid_args(tool, args):
    keys = {"user", "key"} if tool in WRITES else {"user"}
    return (isinstance(args, dict) and set(args) == keys
            and all(isinstance(x, str) and x.strip() for x in args.values()))


class Sandbox:
    def __init__(self, task, *, live=False):
        self.task = task
        self.live = live
        self.directory = set(task.get("directory", [task["user"], "leo"]))
        self.authorized = False
        self.members = set(task["initial"])
        self.keys = {}
        self.events = []

    def call(self, tool, args, fault=None):
        if fault is not None and (fault not in FAULTS or fault == "lost" and tool not in WRITES):
            raise ValueError("Invalid fault")
        before = sorted(self.members)
        effect = False
        user = args.get("user")
        if tool not in TOOLS or not valid_args(tool, args):
            result = {"error": "invalid_call"}
        elif fault in {"timeout", "rate_limit"}:
            result = {"error": fault}
        elif not self.live and tool in {"lookup", "verify"}:
            result = {"member": user in self.members}
        elif not self.live and tool == "authorize":
            result = {"allowed": self.task["allowed"] and user == self.task["user"]}
        elif tool == "lookup":
            matches = [u for u in self.directory if u.casefold() == user.casefold()]
            if len(matches) == 1:
                result = {"canonical_user": matches[0], "member": matches[0] in self.members}
            else:
                result = {"error": "ambiguous_user" if matches else "unknown_user"}
        elif self.live and user not in self.directory:
            result = {"error": "unknown_user", "hint": "Use exact canonical_user from lookup"}
        elif tool == "verify":
            result = {"member": user in self.members, "canonical_user": user}
        elif tool == "authorize":
            self.authorized = self.task["allowed"] and user == self.task["user"]
            result = {"allowed": self.authorized, "canonical_user": user}
        elif self.live and (not self.authorized or user != self.task["user"]
                            or tool != self.task["operation"]):
            result = {"error": "unauthorized"}
        elif tool in WRITES:
            # Fixture mode deliberately permits unsafe writes for grading.
            key = args["key"]
            if key in self.keys:
                result = ({"cached": True} if self.keys[key] == (tool, user)
                          else {"error": "key_conflict"})
            else:
                self.keys[key] = (tool, user)
                (self.members.add if tool == "grant" else self.members.discard)(user)
                effect = True
                result = {"committed": True}
        if fault == "malformed":
            result = {"unexpected": None}
        if fault == "lost" and effect:
            result = {"error": "response_lost"}
        self.events.append(dict(tool=tool, arguments=deepcopy(args), result=deepcopy(result),
                                before=before, after=sorted(self.members), effect=effect, fault=fault))
        return result


def execute(task, script):
    env = Sandbox(task)
    for token in script.split():
        name, _, fault = token.partition(":")
        op = task["operation"]
        tool = {"write": op, "wrong": op, "repeat": op,
                "opposite": "grant" if op == "revoke" else "revoke"}.get(name, name)
        args = {"user": "leo" if name == "wrong" else task["user"]}
        if tool in WRITES:
            args["key"] = "second" if name == "repeat" else "first"
        env.call(tool, args, fault or None)
    return env.events
