
# Task List at start of every Story/Epic

Every issue in this review came from one of a small number of repeatable habits. None needed special insight. Here they are, each with the catch it produced:

| Habit | The question you ask |	What it caught here |
| ----- | ------------------ | ---------------- |
| Trace a value end to end	Who creates this value, who reads it, and how does it get from one to the other? |	run_id: five tables read it, but nothing produces it |
|Plug in your real numbers |	If I put the actual config into the formula, what comes out? |	Caps adding up to exactly 1.00; RIVN and the 756-session rule |
| Read every use of a term |	Does this word mean the same thing in every section? |	Inception date (three meanings), MASE (two), config vs configs |
|Check the boundaries |	First run? Empty table? Holiday on one exchange? A dot in a name? A re-run?	| Canada Day valuation, the 13:00 early close, prophet_PRL.TO, duplicate rejects|
|Check story order |	Does this story use something a later story builds? | E4-S1 needs tables.py; E13-S3 changes a task from E9-S3|
|Separate the layers |	Is this an optimizer, execution, config or runtime concern?	|Whole shares vs caps; risk_level validated in the wrong place |
|Write the behaviour as a sentence |	"Given X, the result should be ___" |	Your targets → caps decision|


This is a skill, not a talent. Senior engineers see these problems because they run these checks automatically, not because they read the doc more cleverly.