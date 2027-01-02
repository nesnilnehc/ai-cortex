import {dictionary} from './locale.mjs?v=skill-catalog-20270102-b92f5cd-agent-harness';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
