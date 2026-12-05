# IELTS Claude skills

Claude skills for IELTS teaching, plus Anti-AI-Writing for cleaning up text before it goes to students or colleagues. Each folder in `skills/` holds a `SKILL.md` plus any references and scripts it uses. The `.skill` files at the top level are packaged versions of some of them.

To use one in Claude Code, copy its folder into `~/.claude/skills/`. To use one in claude.ai, zip the folder and upload it under Settings > Capabilities > Skills.

| Skill | What it does |
|---|---|
| [Anti-AI-Writing](skills/Anti-AI-Writing/) | Use when drafting any text the user could copy and send to another person — emails, messages, comments, replies, essays, posts, bios, cover letters, reviews, announcements. Audit… |
| [ielts-answer-explainer](skills/ielts-answer-explainer/) | Answer and explain IELTS Reading and Listening practice tests. Use whenever a user supplies an IELTS Reading passage or Listening transcript with its questions — as a PDF, images,… |
| [ielts-feedback-doc](skills/ielts-feedback-doc/) | Grade an IELTS Writing essay (Task 1, Task 2, or both) and produce a Word document where the original text is marked up inline using Track Changes and Comments, in the style of a… |
| [ielts-grading](skills/ielts-grading/) | Grade IELTS Writing Task 1 and Task 2 responses like a trained IELTS examiner. Use this skill whenever a user submits an IELTS essay, writing sample, or Task 1 report for grading,… |
| [ielts-speaking-marker](skills/ielts-speaking-marker/) | Automates IELTS Speaking assessment marking from annotated band descriptor PDFs. Use this skill whenever a teacher has a PDF of IELTS Speaking Band Descriptor sheets where bullet… |
| [ielts-writing-coach](skills/ielts-writing-coach/) | Use this skill whenever the user wants approaches and sample answers for IELTS Writing tasks — Task 1, Task 2, or both. Triggers include: 'draft a model answer for this Task 2',… |
