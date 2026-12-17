import { WebR } from 'webr';
import fs from 'node:fs/promises';
import path from 'node:path';

const [input, dest] = process.argv.slice(2);
if (!input || !dest) throw new Error('Usage: node run_webr.mjs INPUT OUTPUT_DIR');
const runtime = new WebR();
try {
  await runtime.init();
  const original = await fs.readFile(new URL('./analyze.R', import.meta.url), 'utf8');
  const code = original.split('tryCatch(main(), error = function(e) {')[0];
  const csv = '/tmp/' + path.basename(input);
  await runtime.FS.writeFile(csv, await fs.readFile(input));
  await runtime.evalRVoid(code);
  await runtime.evalRVoid('commandArgs <- function(...) c('+JSON.stringify(csv)+',"/tmp/results","real"); main()');
  const files = ['paired_by_seed.csv','arms_summary.csv','paired_summary.csv','paired_plots.pdf','provenance.txt'];
  await fs.mkdir(dest);
  for (const file of files) {
    const content = await runtime.FS.readFile('/tmp/results/' + file);
    await fs.writeFile(path.join(dest,file),content,{flag:'wx'});
  }
} finally {
  await runtime.close();
}
