"""Interpreter for the part of the NVSE script language the PB25K clock scripts use, and a model of the drums.

It exists to run PB25K_Clock_Update.txt (original and changed) outside the game. It is not a general
NVSE interpreter: it knows the statements and commands those three script files contain and stops on
anything else. It does not prove that xNVSE compiles a file; only the game does that.

The drum model follows JIP LN's source (functions_jip/jip_fn_misc_ref.h, internal/Ni_types.cpp):
  SetNifBlockRotation name x y z transform pcNode
      transform 1: local = local * E(x, y, z)      (NiMatrix33::Rotate, MultiplyMatrices is this * B)
      transform 2: local = E(x, y, z)              (NiMatrix33::FromEulerPRYInv)
      transform 0 is FromEulerPRY, the transpose convention; the clock scripts do not use it
  GetNifBlockRotation name 2 pcNode -> ToEulerPRYInv(local) in degrees
  E(x, y, z) = Rz(z) * Ry(y) * Rx(x), row-major, column vectors.
"""
import math
import re

DEG = math.pi / 180.0


# ---------------------------------------------------------------- matrices

def euler_inv(x, y, z):
    """NiMatrix33::FromEulerPRYInv, angles in degrees."""
    sx, cx = math.sin(x * DEG), math.cos(x * DEG)
    sy, cy = math.sin(y * DEG), math.cos(y * DEG)
    sz, cz = math.sin(z * DEG), math.cos(z * DEG)
    return (
        cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz,
        cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz,
        -sy, cy * sx, cy * cx,
    )


def to_euler_inv(m):
    """NiMatrix33::ToEulerPRYInv, degrees."""
    return [math.atan2(m[7], m[8]) / DEG, math.asin(max(-1.0, min(1.0, -m[6]))) / DEG,
            math.atan2(m[3], m[0]) / DEG]


def mul(a, b):
    return tuple(sum(a[r * 3 + k] * b[k * 3 + c] for k in range(3)) for r in range(3) for c in range(3))


def transpose(m):
    return (m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8])


# ---------------------------------------------------------------- the world

class World:
    """Game state the clock scripts read and write."""

    def __init__(self, rest):
        self.rest = dict(rest)            # drum name -> rest matrix from the NIF
        self.wheels = dict(rest)          # current local rotation
        self.nodes = True                 # the first-person model is loaded
        self.aux = {}
        self.globals = {0x35: 2281.0, 0x36: 9.0, 0x37: 20.0, 0x38: 12.0}
        self.menu = 0                     # 0 game mode, 1 the Pip-Boy menus
        self.dt = 1.0 / 60.0
        self.commands = 0                 # SetNifBlockRotation calls, for cost checks

    def reset_model(self):
        """The engine builds the first-person model again: every drum is back at rest."""
        self.wheels = dict(self.rest)

    def turn_from_rest(self, name):
        """Angle about the drum's own X axis from rest, in degrees, and how far the rotation is from a pure X turn."""
        r = mul(transpose(self.rest[name]), self.wheels[name])
        return math.atan2(r[7], r[8]) / DEG, 1.0 - r[0]


COMMAND_ARGS = {  # name -> (required, optional)
    "auxvargetflt": (1, 0), "auxvarsetflt": (2, 0),
    "getnifblockrotation": (1, 2), "setnifblockrotation": (4, 2),
    "getformfrommod": (2, 0), "getglobalvalue": (1, 0), "floor": (1, 0),
    "getsecondspassed": (0, 0), "menumode": (0, 1),
    "compilescript": (1, 1), "setgamemainloopcallback": (1, 3), "setoncontroldowneventhandler": (2, 1),
}


def run_command(world, name, args):
    if name == "auxvargetflt":
        return world.aux.get(args[0], 0.0)
    if name == "auxvarsetflt":
        world.aux[args[0]] = float(args[1])
        return 0.0
    if name == "getnifblockrotation":
        mode = int(args[1]) if len(args) > 1 else 0
        if mode != 2:
            raise NotImplementedError("GetNifBlockRotation: only mode 2 is modelled")
        if not world.nodes or args[0] not in world.wheels:
            return 0.0
        return to_euler_inv(world.wheels[args[0]])
    if name == "setnifblockrotation":
        transform = int(args[4]) if len(args) > 4 else 0
        if not world.nodes or args[0] not in world.wheels:
            return 0.0
        e = euler_inv(float(args[1]), float(args[2]), float(args[3]))
        if transform == 1:
            world.wheels[args[0]] = mul(world.wheels[args[0]], e)
        elif transform in (2, 3):
            world.wheels[args[0]] = e
        else:
            raise NotImplementedError(f"SetNifBlockRotation: transform {transform} is not modelled")
        world.commands += 1
        return 0.0
    if name == "getformfrommod":
        return ("form", int(args[1], 16))
    if name == "getglobalvalue":
        return world.globals[args[0][1]]
    if name == "floor":
        return float(math.floor(args[0]))
    if name == "getsecondspassed":
        return world.dt
    if name == "menumode":
        if args:
            return 1.0 if world.menu == int(args[0]) else 0.0
        return 1.0 if world.menu else 0.0
    if name == "compilescript":
        return ("script", args[0])
    if name in ("setgamemainloopcallback", "setoncontroldowneventhandler"):
        return 0.0
    raise NotImplementedError(name)


# ---------------------------------------------------------------- tokens

TOKEN = re.compile(r'''\s*(?:
      (?P<str>"[^"]*")
    | (?P<num>\d+\.\d+|\d+)
    | (?P<id>[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)?)
    | (?P<op>:=|==|!=|<=|>=|&&|\|\||[-+*/<>()\[\]{}])
    )''', re.X)


def tokenize(line, where):
    line = line.split(";", 1)[0].rstrip()
    out, pos = [], 0
    while pos < len(line):
        m = TOKEN.match(line, pos)
        if not m:
            raise SyntaxError(f"{where}: cannot read {line[pos:]!r}")
        kind = m.lastgroup
        out.append((kind, m.group(kind), m.start(kind), m.end()))
        pos = m.end()
    return out


class Parser:
    def __init__(self, tokens, where):
        self.t, self.i, self.where = tokens, 0, where

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None, -1, -1)

    def take(self, value=None):
        tok = self.peek()
        if tok[0] is None or (value is not None and tok[1] != value):
            raise SyntaxError(f"{self.where}: expected {value!r}, found {tok[1]!r}")
        self.i += 1
        return tok

    def done(self):
        return self.i >= len(self.t)

    LEVELS = [("||",), ("&&",), ("==", "!=", "<", ">", "<=", ">="), ("+", "-"), ("*", "/")]

    def expr(self, level=0):
        if level == len(self.LEVELS):
            return self.unary()
        left = self.expr(level + 1)
        while self.peek()[0] == "op" and self.peek()[1] in self.LEVELS[level]:
            op = self.take()[1]
            left = ("bin", op, left, self.expr(level + 1))
        return left

    def unary(self):
        if self.peek()[1] == "-" and self.peek()[0] == "op":
            self.take()
            return ("neg", self.unary())
        return self.postfix()

    def postfix(self):
        node = self.primary()
        while self.peek()[1] == "[" and self.peek()[0] == "op":
            self.take()
            idx = self.expr()
            self.take("]")
            node = ("index", node, idx)
        return node

    def primary(self):
        kind, text, _start, _end = self.peek()
        if kind == "num":
            self.take()
            return ("num", float(text))
        if kind == "str":
            self.take()
            return ("str", text[1:-1])
        if kind == "op" and text == "(":
            self.take()
            node = self.expr()
            self.take(")")
            return node
        if kind == "id":
            self.take()
            low = text.lower()
            cmd = low[len("player."):] if low.startswith("player.") else low
            if cmd in COMMAND_ARGS:
                need, extra = COMMAND_ARGS[cmd]
                args = []
                while len(args) < need + extra and self.arg_follows():
                    args.append(self.arg())
                if len(args) < need:
                    raise SyntaxError(f"{self.where}: {text} needs {need} arguments, has {len(args)}")
                return ("call", cmd, args)
            if low == "ar_null":
                return ("num", 0.0)
            if "." in text:
                raise SyntaxError(f"{self.where}: unknown command {text}")
            return ("var", low)
        raise SyntaxError(f"{self.where}: unexpected {text!r}")

    def attached_minus(self):
        kind, text, start, end = self.peek()
        if kind == "op" and text == "-" and self.i + 1 < len(self.t):
            nxt = self.t[self.i + 1]
            return nxt[0] == "num" and nxt[2] == end
        return False

    def arg_follows(self):
        kind, text, _s, _e = self.peek()
        return kind in ("num", "str", "id") or (kind == "op" and text == "(") or self.attached_minus()

    def arg(self):
        """One whitespace-separated command argument: a literal, a variable or an expression in parentheses."""
        if self.attached_minus():
            self.take()
            return ("neg", self.primary())
        return self.postfix()


# ---------------------------------------------------------------- statements

DECL = {"ref", "float", "int", "array_var", "string_var", "short", "long"}


class Script:
    def __init__(self, text, name="script"):
        self.name = name
        self.types = {}
        self.params = []
        rows = []
        for n, raw in enumerate(text.splitlines(), 1):
            toks = tokenize(raw, f"{name}:{n}")
            if toks:
                rows.append((n, toks))
        self.rows, self.pos = rows, 0
        self.body = self.block(())
        if self.pos != len(self.rows):
            raise SyntaxError(f"{name}:{self.rows[self.pos][0]}: statement outside a block")

    def head(self):
        return self.rows[self.pos][1][0][1].lower() if self.pos < len(self.rows) else None

    def block(self, stops):
        out = []
        while self.pos < len(self.rows) and self.head() not in stops:
            n, toks = self.rows[self.pos]
            where = f"{self.name}:{n}"
            word = toks[0][1].lower()
            p = Parser(toks, where)
            self.pos += 1
            if word in DECL:
                p.take()
                self.types[p.take()[1].lower()] = word
            elif word == "begin":
                p.take()
                p.take()  # Function
                p.take("{")
                while p.peek()[1] != "}":
                    self.params.append(p.take()[1].lower())
                p.take("}")
                out.extend(self.block(("end",)))
                if self.head() != "end":
                    raise SyntaxError(f"{where}: begin without end")
                self.pos += 1
                continue
            elif word == "let":
                p.take()
                target = p.take()[1].lower()
                p.take(":=")
                out.append(("let", target, p.expr(), where))
            elif word == "if":
                p.take()
                arms = [(p.expr(), None)]
                self.check_end(p, where)
                arms[0] = (arms[0][0], self.block(("elseif", "else", "endif")))
                other = []
                while self.head() == "elseif":
                    n2, toks2 = self.rows[self.pos]
                    p2 = Parser(toks2, f"{self.name}:{n2}")
                    p2.take()
                    cond = p2.expr()
                    self.check_end(p2, f"{self.name}:{n2}")
                    self.pos += 1
                    arms.append((cond, self.block(("elseif", "else", "endif"))))
                if self.head() == "else":
                    self.pos += 1
                    other = self.block(("endif",))
                if self.head() != "endif":
                    raise SyntaxError(f"{where}: if without endif")
                self.pos += 1
                out.append(("if", arms, other, where))
                continue
            elif word == "return":
                p.take()
                out.append(("return", where))
            elif word in ("elseif", "else", "endif", "end"):
                raise SyntaxError(f"{where}: {word} without its opening statement")
            else:
                node = p.expr()
                if node[0] != "call":
                    raise SyntaxError(f"{where}: not a statement")
                out.append(("cmd", node, where))
            self.check_end(p, where)
        return out

    @staticmethod
    def check_end(p, where):
        if not p.done():
            raise SyntaxError(f"{where}: unexpected {p.peek()[1]!r} at the end of the line")

    # ------------------------------------------------------------ running

    class Return(Exception):
        pass

    def run(self, world, *args):
        """One call. Local variables do not survive the call, as in a user-defined function."""
        env = dict.fromkeys(self.types, 0.0)
        for name, value in zip(self.params, args):
            env[name] = float(value)
        try:
            self.exec(self.body, env, world)
        except Script.Return:
            pass

    def exec(self, block, env, world):
        for st in block:
            kind = st[0]
            if kind == "let":
                if st[1] not in self.types:
                    raise NameError(f"{st[3]}: variable {st[1]} is not declared")
                value = self.eval(st[2], env, world, st[3])
                if self.types[st[1]] in ("int", "short", "long") and isinstance(value, float):
                    value = float(math.floor(value))
                env[st[1]] = value
            elif kind == "if":
                for cond, body in st[1]:
                    if self.truth(self.eval(cond, env, world, st[3])):
                        self.exec(body, env, world)
                        break
                else:
                    self.exec(st[2], env, world)
            elif kind == "return":
                raise Script.Return()
            else:
                self.eval(st[1], env, world, st[2])

    @staticmethod
    def truth(v):
        if isinstance(v, (list, tuple, str)):
            return True
        return v != 0

    def eval(self, node, env, world, where):
        kind = node[0]
        if kind == "num" or kind == "str":
            return node[1]
        if kind == "var":
            if node[1] not in env:
                raise NameError(f"{where}: variable {node[1]} is not declared")
            return env[node[1]]
        if kind == "neg":
            return -self.eval(node[1], env, world, where)
        if kind == "index":
            base = self.eval(node[1], env, world, where)
            if not isinstance(base, list):
                raise TypeError(f"{where}: index into a value that is not an array")
            return base[int(self.eval(node[2], env, world, where))]
        if kind == "call":
            return run_command(world, node[1], [self.eval(a, env, world, where) for a in node[2]])
        op = node[1]
        a = self.eval(node[2], env, world, where)
        if op == "&&":
            return 1.0 if self.truth(a) and self.truth(self.eval(node[3], env, world, where)) else 0.0
        if op == "||":
            return 1.0 if self.truth(a) or self.truth(self.eval(node[3], env, world, where)) else 0.0
        b = self.eval(node[3], env, world, where)
        if op in ("==", "!="):
            same = (not isinstance(a, list) and not isinstance(b, list) and a == b)
            return 1.0 if same == (op == "==") else 0.0
        if isinstance(a, (list, tuple, str)) or isinstance(b, (list, tuple, str)):
            raise TypeError(f"{where}: arithmetic on a value that is not a number")
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return a / b
        return 1.0 if {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op] else 0.0
