import {dictionary} from './locale.mjs?v=skill-catalog-20261230-910cfbe-ui-design';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
