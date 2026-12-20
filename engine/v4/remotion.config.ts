import { existsSync } from 'node:fs';
import { Config } from '@remotion/cli/config';

Config.setEntryPoint('src/index.ts');

// ANGLE draws WebGL on the laptop's GPU through Direct3D instead of in software.
Config.setChromiumOpenGlRenderer('angle');
Config.setDelayRenderTimeoutInMilliseconds(120000);

// Use the Chrome already on the laptop; without this Remotion downloads its own browser.
const chrome = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
if (existsSync(chrome)) {
  Config.setBrowserExecutable(chrome);
  Config.setChromeMode('chrome-for-testing');
}
