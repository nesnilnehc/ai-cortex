import {dictionary} from './locale.mjs?v=skill-catalog-20261225-2ab4b19-integrate-branches';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
