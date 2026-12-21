/-
Adapted for meta evaluation from track_d2/Targets.lean at 27795cb in
https://github.com/plumsirawit/learned-variable-recurrence

MIT License

Copyright (c) 2026 Sirawit Pongnakintr

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
-/
private meta def nm : Name → Json
  | .anonymous => Json.null
  | .str p s => .arr #[nm p, toJson s]
  | .num p n => .arr #[nm p, toJson n]

private meta def lev : Level → Json
  | .zero => toJson "zero"
  | .succ a => .arr #[toJson "s", lev a]
  | .max a b => .arr #[toJson "max", lev a, lev b]
  | .imax a b => .arr #[toJson "imax", lev a, lev b]
  | .param p => .arr #[toJson "p", nm p]
  | .mvar _ => panic! "open level"

private meta partial def typ : Expr → Json
  | .bvar i => .arr #[toJson "b", toJson i]
  | .sort l => .arr #[toJson "sort", lev l]
  | .const n ls => .arr #[toJson "const", nm n, .arr ((ls.map lev).toArray)]
  | .app f x => .arr #[toJson "app", typ f, typ x]
  | .lam _ t b k => .arr #[toJson "lam", toJson (reprStr k), typ t, typ b]
  | .forallE _ t b k => .arr #[toJson "forall", toJson (reprStr k), typ t, typ b]
  | .letE _ t v b d => .arr #[toJson "let", typ t, typ v, typ b, toJson d]
  | .lit (.natVal n) => .arr #[toJson "n", toJson n]
  | .lit (.strVal s) => .arr #[toJson "str", toJson s]
  | .mdata _ e => typ e
  | .proj n i e => .arr #[toJson "proj", nm n, toJson i, typ e]
  | _ => panic! "open expression"
