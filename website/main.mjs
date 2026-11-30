import {initializeNavigation} from './site-navigation.mjs?v=orchestrate-ui-design-0-1-2-20261130';
import { initializeTheme } from './theme.mjs?v=orchestrate-ui-design-0-1-2-20261130';
import { initializeLanguage } from './language.mjs?v=orchestrate-ui-design-0-1-2-20261130';
import { bindCopyButton } from './copy.mjs?v=orchestrate-ui-design-0-1-2-20261130';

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

import './explore/explorer-host.mjs?v=orchestrate-ui-design-0-1-2-20261130';
