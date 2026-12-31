# VA Rating Tool · VRT

**Planning and review only.** VRT is an independent proposal for helping veterans prepare for an appointment, explain what they actually experience and find reliable help. There is no application to install. Nothing here contacts VA, files a claim or determines a disability rating.

## If your appointment is coming up

[Start with the veteran guide](docs/guide/README.md) or [open the large-print paper worksheet](review/Appointment-worksheet.rtf). Read the instructions in your appointment notice. The worksheet is optional. Keep completed copies private and out of GitHub issues, comments and pull requests.

## If you are reviewing the design

1. [Read the short overview](docs/00_START_HERE.md) and [decide what belongs in the first version](docs/11_KEEP_IT_SIMPLE.md).
2. [Review the requirements, research and risks](REVIEW.md). This index identifies the proposed baseline where earlier documents disagree.
3. [Walk through the pseudocode](pseudocode/review/01-session.md) after reviewing the written requirements. No implementation is authorized by these files.

## Where to look

| Folder | Purpose |
|---|---|
| [docs/guide](docs/guide/) | Appointment preparation, evidence, review options, official forms and accredited help |
| [docs/review](docs/review/) | Proposed product, functional and system requirements, risk register, milestones and acceptance matrix |
| [docs/regulatory](docs/regulatory/) | Rating schedule, boundaries and source governance |
| [docs/architecture](docs/architecture/) | Public-source retrieval, privacy, Gemini assessment, costs and open-source choices |
| [pseudocode/review](pseudocode/review/) | Proposed end-to-end flows and failure handling |
| [review](review/) | Paper materials for a design walkthrough |
| [research](research/) and [resources](resources/) | Earlier research leads and sample source inventory. Recheck before use |

Earlier numbered engineering studies in the roots of docs and pseudocode explore a larger product. Their claims of compliance, pricing, eligibility logic and readiness are unapproved. The review index takes precedence for this proposal.

The repository includes a [GPL license file](LICENSE). Confirm project licensing and third-party rights before distributing software or reusing external material. No endorsement by VA is implied.
