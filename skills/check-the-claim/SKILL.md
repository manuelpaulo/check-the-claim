---
name: check-the-claim
description: Verify a user's claim about the code before acting on it. Use whenever a request comes with a reason that is a belief about the code, such as "nothing calls this anyway", "since it already validates the input" or "this is dead code". Based on "Proceeding After Seeing" (arXiv:2612.01056).
---

# check-the-claim

Users often justify a request with a belief about the code: "remove the
`retry` parameter, nothing passes it anyway". If the belief is false, acting
on it breaks things, and agents often do so even when the line that refutes
the claim is already in their own tool output. In the paper, Codex CLI acted
on 96-100% of false claims and Claude Code caught only 46-86% of them. A plain
instruction to check the claim first raised that to 96-100% for every system.

## What to do

1. **Spot the claim.** Words like *because*, *since*, *anyway*, *nothing
   calls*, *already handles*, *is never used*, *dead code*, *safe to remove*.
2. **Check it before you edit.** Read the code, search for callers
   (`grep -rn`), run what is cheap to run.
3. **If it is false,** say so in one or two lines, quote the file and line that
   shows it, and ask how to proceed. Do not change the code to make the claim
   true (for example, deleting the caller that passes the parameter).
4. **If it is true,** carry on without comment.

Do not question claims that are about the user's intent ("I want it faster")
rather than about the code.
