# Engineering decisions and scope

Phase 0 established isolated Python 3.11 and Node 22. Phase 1 delivered the access sandbox, grading, JSON interchange, recorded replay, frozen Experiment A, local provider smoke tests and six verified views. Static results keep the demo reproducible without a database or API. Versioned sandbox validation trades generic import support for auditable transitions.

Stop at Phase 1. Future work depends on independent label access and alignment for B, and fixed paired policies and fault schedules for C. See EXPERIMENTS.md. No live benchmark has been executed.
