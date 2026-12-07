import {dictionary} from './locale.mjs?v=skill-catalog-20261207-acee733';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
