import {dictionary} from './locale.mjs?v=upgrade-dependencies-2-0-0-20261204';
import {findSkills} from './workflow.mjs?v=upgrade-dependencies-2-0-0-20261204';
export function getSimpleGate(id){if(!Object.hasOwn(dictionary.extras.gates,id))throw Error('Unknown gate state');return structuredClone(dictionary.extras.gates[id]);}
export function getToolGroups(query=''){const matches=findSkills({query});return dictionary.extras.lookup.map(group=>({...group,skills:matches.filter(skill=>group.skills.includes(skill.id))})).filter(group=>group.skills.length);}
