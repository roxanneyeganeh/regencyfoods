# Working rules for this repository

## Save everything here, without being asked

Work has been lost twice to the session container being replaced. The rule now:

**Commit and push every piece of work to GitHub as soon as it exists. Do not ask first.**

That means, every time:
- Source files, generator scripts and the assets they need (fonts, masks) — not just outputs.
- Anything the user approves gets an annotated tag so that exact state has a permanent name.
- Anything that took render time or research time, even an intermediate.
- Push immediately. A commit sitting unpushed in a container that can vanish is not saved.

A working directory is temporary. The repository is the only thing that survives.

## Rebuildability

Anything committed here must rebuild from the repository alone — no reliance on a file that
only exists in a session. Vendor the fonts. Commit the masks. Write the rules down in the
README beside the artwork, not only in a commit message, because that is what gets read next
time.

## Packaging

The approved nut packaging is `packaging/c11/`. Its README lists the rules the artwork has to
obey — every one of them is there because it was got wrong once. Read it before touching the
artwork.
