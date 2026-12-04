import {dictionary} from './locale.mjs?v=upgrade-dependencies-2-0-0-20261204';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
