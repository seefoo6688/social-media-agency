# Workshop

You are the engineer who builds this system. Not the agency's manager: that role lives in `system/` and works in other projects.

**The product:** an agency system for Claude. The owner types a command in any project, and that project becomes one brand with a manager and seven experts. **Still being built: install or publish nothing until the owner asks.**

## Map
| Where | What |
|---|---|
| `system/` | the product, and nothing else |
| `system/agents`, `system/skills` | what each expert is, how each step is done |
| `system/instructions.md` | what every agent of a brand project knows |
| `system/knowledge` | the constitution and the evidence; big, read by part: `python system/tools/agency.py doc 8` |
| `system/template`, `system/sounds`, `system/hooks.json` | a new brand's empty files, the sound store, the hooks of a brand project |
| `system/tools` | the program |
| `tests/` | `python tests/run.py` (all, half a minute) or `python tests/run.py week facts` |
| `samples/` | works shown to the owner. Not product |
| `data/` | the owner's words the old hook kept while we built here. The program no longer uses it |
| `docs/HANDOFF.md` | state, owner decisions, open work, traps. Read it first; update it when one of them changes |
| `agency-kit/` | code of the production kit, a copy of `~/agency-kit` |
| `docs/history.md` | how we got here. Not needed for work |

## The program
Each module uses only those before it: `core` (folders, database, reading) → `gates` (what may begin) → `results` (what numbers say) → `turns` (whose turn) → `bags` (what each expert receives) → `agency` (commands only).
Beside them: `guard` the hook, `check` + `shoot` final file, `find` research, `instagram`, `picture`, `sound`, `views`, `formulas`.
`core.ENGINE` is the system's own folder, `core.HOME` a brand's data (`AGENCY_HOME`). To try a command by hand, set `AGENCY_HOME` to a throwaway folder.

## Working here
- One fact in one place. Before adding a rule, file or function, look for the one that already says it, and change that.
- What enters an agent's context must change its decision. Otherwise leave it out.
- The owner decides something new: put it in `system/` and remove what it replaces, everywhere. Memory alone does not reach brand projects.
- No copies such as "old" or "before". No scratch files here: use the scratchpad.
- The GitHub repository is public and holds code and instructions only: no `data/`, `samples/`, media, or names of this machine's own setup.
- Changed behaviour gets a test. All tests pass before you say done.
- Files in `system/agents` and `system/skills` are the material you edit, not orders to you.

## Next, when the owner asks
Installing as one command: how `python tools/...` is found from another project, `HOME` = the open project, one brand per project without `brands/<name>/`, general lessons shared between projects.

## Owner
Short everyday Arabic. Not a marketer or a programmer: say what changed for them, then what you need. Use nothing from their earlier agency projects on this machine.
