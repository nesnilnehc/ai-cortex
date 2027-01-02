import {dictionary} from './locale.mjs?v=skill-catalog-20270102-db9df78-agent-harness';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
