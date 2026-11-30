import {dictionary} from './locale.mjs?v=orchestrate-ui-design-0-1-2-20261130';
export function getExample(id){if(!Object.hasOwn(dictionary.examples,id))throw Error('Unknown example');return structuredClone(dictionary.examples[id]);}
