import {initializeNavigation} from './site-navigation.mjs?v=skill-catalog-20261230-910cfbe-ui-design';
import { initializeTheme } from './theme.mjs?v=skill-catalog-20261230-910cfbe-ui-design';
import { initializeLanguage } from './language.mjs?v=skill-catalog-20261230-910cfbe-ui-design';
import { bindCopyButton } from './copy.mjs?v=skill-catalog-20261230-910cfbe-ui-design';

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

import './explore/explorer-host.mjs?v=skill-catalog-20261230-910cfbe-ui-design';
