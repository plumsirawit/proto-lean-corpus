"""Shadow-only natural metadata check. Pin one reviewed name per experiment."""

from formalmath_profile import replace_one


def name_term(tree):
    """Render only closed Lean constructors, never interpolate source text."""
    if tree == [[], "test"]:
        raise ValueError("negative control")
    parts = []
    while tree != []:
        if type(tree) is not list or len(tree) != 2 or len(parts) >= 64:
            raise ValueError("invalid key")
        tree, field = tree
        if type(field) is int and 0 <= field < 2**64:
            parts.append(("num", str(field)))
        elif (type(field) is str and 0 < len(field) <= 256
              and all(c.isprintable() for c in field)):
            codes = ", ".join(f"Char.ofNat {ord(c)}" for c in field)
            parts.append(("str", f"(String.ofList [{codes}])"))
        else:
            raise ValueError("invalid component")
    if not parts:
        raise ValueError("empty key")
    value = "Name.anonymous"
    for tag, field in reversed(parts):
        value = f"(Name.{tag} {value} {field})"
    return value


def shadow(source, reviewed):
    key = name_term(reviewed)
    source = replace_one(source, """          let .ofBool flag := value | throwError "unreviewed metadata"
          fields := fields.push (Json.arr #[nameTree key,toJson ("bool",flag)])""",
                         f"""          match value with
          | .ofBool flag =>
            fields := fields.push (Json.arr #[nameTree key,toJson ("bool",flag)])
          | .ofNat n =>
            unless key == {key} do throwError "unreviewed metadata"
            fields := fields.push (Json.arr #[nameTree key,toJson ("nat",n)])
          | _ => throwError "unreviewed metadata" """.rstrip())
    return replace_one(source, "  let probe := Expr.proj `Prod 1 n",
                       f"""  let reviewedKey := {key}
  let numbered := Expr.mdata (KVMap.empty.setNat reviewedKey 37) n
  let encoded := Json.arr #[toJson 1, .arr #[toJson ("nat",37),
    .arr #[.str "mdata",.arr #[.arr #[nameTree reviewedKey,toJson ("nat",37)]],toJson 0]]]
  unless (← proofReceipt numbered) == encoded do throwError "natural metadata"
  let probe := Expr.proj `Prod 1 n""")
