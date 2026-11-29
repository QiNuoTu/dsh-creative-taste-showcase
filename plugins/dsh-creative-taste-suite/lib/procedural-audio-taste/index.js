import { defineComponent } from '../component.js';
import { COMPONENTS } from '../specs.js';

const spec = COMPONENTS.find((entry) => entry.id === 'creative-procedural-audio-taste');
const component = defineComponent(spec);

export const name = component.name;
export const inject = component.inject;
export const Config = component.Config;
export const apply = component.apply;
