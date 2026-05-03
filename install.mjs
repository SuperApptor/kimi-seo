#!/usr/bin/env node
/**
 * Kimi-SEO Installer
 * ------------------
 * Copies the plugin into ~/.kimi/plugins/kimi-seo/
 */

import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

const HOME = os.homedir();
import { fileURLToPath } from 'node:url';
const SOURCE_DIR = path.dirname(fileURLToPath(import.meta.url));
const PLUGIN_DIR = path.join(HOME, '.kimi', 'plugins', 'kimi-seo');

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDir(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

console.log('Installing Kimi-SEO plugin...');
console.log(`  Source: ${SOURCE_DIR}`);
console.log(`  Target: ${PLUGIN_DIR}`);

try {
  fs.mkdirSync(PLUGIN_DIR, { recursive: true });
  copyDir(path.join(SOURCE_DIR, 'plugin'), PLUGIN_DIR);
  console.log('\n✅ Kimi-SEO installed successfully!');
  console.log('\nAvailable tools:');
  console.log('  - seo_audit     : Quick SEO audit');
  console.log('  - seo_page      : Deep page analysis');
  console.log('  - seo_technical : Technical SEO checklist');
  console.log('  - seo_schema    : Schema.org validation');
  console.log('  - seo_local     : Local SEO audit');
  console.log('\nRestart Kimi CLI to load the plugin.');
} catch (err) {
  console.error('❌ Installation failed:', err.message);
  process.exit(1);
}
