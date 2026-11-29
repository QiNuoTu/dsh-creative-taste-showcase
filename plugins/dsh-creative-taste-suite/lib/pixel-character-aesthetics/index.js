import { defineComponent } from '../component.js';
import { COMPONENTS } from '../specs.js';

const spec = COMPONENTS.find((entry) => entry.id === 'creative-pixel-character-aesthetics');
const component = defineComponent(spec);

export const name = component.name;
export const inject = component.inject;
export const Config = component.Config;
export const apply = component.apply;
