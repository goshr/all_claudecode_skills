// Local addition: in cloud sessions Remotion cannot download its own browser, so use the pre-installed one.
import {Config} from '@remotion/cli/config';
import fs from 'fs';
const pre = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
if (fs.existsSync(pre)) Config.setBrowserExecutable(pre);
