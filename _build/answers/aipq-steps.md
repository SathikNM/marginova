**Six steps are fine. One of them deletes real sales.**

| Step | What it does | Risk |
|---|---|---|
| Source | Reads the file of the till | Low |
| Promoted headers | The first row becomes the names | Low |
| Changed type | Numbers and times | Medium: depends on the region |
| Trimmed text | Takes away spaces | Low |
| **Removed duplicates** | **Deletes rows that look the same** | **High** |
| Removed errors | Deletes rows that it can’t read | High, but today it finds nothing |
| Sorted rows | By time | Low |

**“Removed duplicates” takes away 5 rows, and 20.80 dollars.** But they aren’t mistakes. At 13:06, there are three coffees. I think that three people had a coffee together.

The till says 150.40 dollars. All 36 rows together are 150.40, too. So nothing is there twice.

**When is it a duplicate?** Only if a number that should be unique is there twice, like the number of a receipt. This export doesn’t have one. Please ask for it.

**What I’d do:** delete the step. Keep the errors in a list of their own, instead of removing them. And compare the total with the till each day.
