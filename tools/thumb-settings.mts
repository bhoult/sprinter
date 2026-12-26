// The place, season, weather and hour of every van's picture, taken from tools/builds.mts: node tools/thumb-settings.mts
import { writeFileSync, readdirSync, readFileSync } from 'node:fs';
import { BUILDS } from './builds.mts';
const homes: Record<string, string> = {}; for (const [id, b] of Object.entries(BUILDS as Record<string, { set: string }>)) homes[id] = b.set;
const ids = readdirSync('designs').filter(f => f.endsWith('.json') && f !== 'index.json').map(f => JSON.parse(readFileSync(`designs/${f}`, 'utf8')).id as string); for (const i of ids) if (!homes[i]) console.log('no setting for', i);
writeFileSync('tools/thumb-settings.json', JSON.stringify({ cycle: ['forest summer sun golden', 'desert summer sun morning', 'lake summer sun dusk'], homes }, null, 1) + '\n'); console.log(ids.length, 'vans');
