// The plan set: what every sheet gets, and what it gives back.
import type { Level, Models } from '../ui/plan.ts';
import type { Design, Setting, Summary } from '../ui/summary.ts';

export interface PlanUi { nowSetting(): Setting }
export interface PlanCtx { d: Design; models: Models; L: Level[]; s: Summary; ui: PlanUi }
export interface Sheet { no: string /* G1, A1, H1, F1, N1, E1, W1, M1 ... */; title: string; scale?: string; /** upright paper */ up?: boolean; body: Node; /** one or two sentences under the drawing; the warning is added to every sheet */ foot: string }
