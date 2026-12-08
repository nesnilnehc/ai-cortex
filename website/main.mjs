import {initializeNavigation} from './site-navigation.mjs?v=skill-catalog-20261208-ed15aa6';
import { initializeTheme } from './theme.mjs?v=skill-catalog-20261208-ed15aa6';
import { initializeLanguage } from './language.mjs?v=skill-catalog-20261208-ed15aa6';
import { bindCopyButton } from './copy.mjs?v=skill-catalog-20261208-ed15aa6';

initializeLanguage(window, document.documentElement.lang === 'zh-CN' ? 'zh' : 'en');

initializeTheme(window, document.documentElement, document.querySelector('#theme'));

bindCopyButton(
  document.querySelector('#copy-commands'),
  document.querySelector('#install-commands'),
  document.querySelector('#copy-feedback'),
  navigator.clipboard,
  document.querySelector('#copy-feedback').dataset,
);

initializeNavigation(window,document);

import './explore/explorer-host.mjs?v=skill-catalog-20261208-ed15aa6';
