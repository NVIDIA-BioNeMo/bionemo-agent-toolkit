// SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
// SPDX-License-Identifier: Apache-2.0
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, readdir} from 'node:fs/promises';
import path from 'node:path';

export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

export async function rustNotices(root, wasm) {
  const run = (...args) => execFileSync(args[0], args.slice(1), {cwd:root, encoding:'utf8'}).trim();
  const metadata = JSON.parse(run('cargo', 'metadata', '--format-version', '1', '--locked', '--filter-platform', 'wasm32-unknown-unknown'));
  const tree = run('cargo', 'tree', '--locked', '-p', 'annotation-studio-core', '--target', 'wasm32-unknown-unknown', '--edges', 'normal,build', '--prefix', 'none', '--format', '{p}');
  const selected = new Set([...tree.matchAll(/^([\w-]+) v([^\s]+)/gm)].map(match => `${match[1]}@${match[2]}`));
  const packages = metadata.packages.filter(pkg => selected.has(`${pkg.name}@${pkg.version}`));
  if (!selected.size || packages.length !== selected.size) throw Error('CIF Rust inventory differs from the locked build');
  let notices = '\nCIF WebAssembly Rust dependencies (normal/build, including macros; excludes test-only crates).\n';
  const inventory = [];
  for (const pkg of packages.sort((a,b) => `${a.name}@${a.version}`.localeCompare(`${b.name}@${b.version}`))) {
    const directory = path.dirname(pkg.manifest_path);
    const files = new Set((await readdir(directory, {withFileTypes:true}))
      .filter(file => file.isFile() && /^(licen[cs]e|copying|notice|copyright)([._-]|$)/i.test(file.name))
      .map(file => path.join(directory, file.name)));
    if (pkg.license_file) files.add(path.resolve(directory, pkg.license_file));
    if (pkg.name === 'annotation-studio-core') files.add(path.join(root, 'LICENSE.md'));
    if (!pkg.license || !files.size) throw Error(`Missing full license for Rust crate ${pkg.name}@${pkg.version}`);
    notices += `\n${'='.repeat(72)}\n${pkg.name}@${pkg.version} | ${pkg.license}\n`;
    const hashes = {};
    for (const filename of [...files].sort()) {
      const contents = await readFile(filename);
      notices += `\n--- ${path.basename(filename)} ---\n${contents.toString('utf8').trim()}\n`;
      hashes[path.basename(filename)] = sha256(contents);
    }
    inventory.push({name:pkg.name, version:pkg.version, license:pkg.license, source:pkg.source, notices:hashes});
  }
  return {notices, provenance:{
    target:'wasm32-unknown-unknown',
    cargo_lock_sha256:sha256(await readFile(path.join(root, 'Cargo.lock'))),
    wasm_sha256:sha256(wasm),
    tools:Object.fromEntries(['rustc','cargo','wasm-pack'].map(name => [name, run(name,'--version')])),
    packages:inventory,
  }};
}
