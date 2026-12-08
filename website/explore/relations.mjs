import {dictionary} from './locale.mjs?v=skill-catalog-20261208-ed15aa6';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
