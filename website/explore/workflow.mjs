import metadata from './skill-metadata.json?v=upgrade-dependencies-2-0-0-20261204' with {type:'json'};
import {dictionary} from './locale.mjs?v=upgrade-dependencies-2-0-0-20261204';
export const catalog=Object.freeze(Object.values(metadata.skills).map(skill=>Object.freeze({id:skill.id,description:skill.description,name:dictionary.skills[skill.id].name,purpose:dictionary.skills[skill.id].purpose})));
export function findSkills({query=''}={}){const term=query.trim().toLocaleLowerCase();return catalog.filter(skill=>`${skill.id} ${skill.name} ${skill.purpose} ${skill.description}`.toLocaleLowerCase().includes(term));}
