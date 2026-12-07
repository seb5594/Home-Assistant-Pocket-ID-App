#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const [layoutPath, sourceComponentPath, targetComponentPath] = process.argv.slice(2);
if (!layoutPath || !sourceComponentPath || !targetComponentPath) {
	throw new Error('Usage: patch-footer.cjs <layout.svelte> <BrandFooter.svelte> <target-component.svelte>');
}

const importAnchor = "\timport { Toaster } from '@pocket-id/ui/sonner';";
const renderAnchor = '{@render children()}';
const componentImport = "\timport BrandFooter from '#lib/components/BrandFooter.svelte';";
const footerMarkup = '\t<BrandFooter />';

let layout = fs.readFileSync(layoutPath, 'utf8');
const importCount = layout.split(importAnchor).length - 1;
const renderCount = layout.split(renderAnchor).length - 1;

if (layout.includes(componentImport) || layout.includes(footerMarkup)) {
	if (layout.includes(componentImport) && layout.includes(footerMarkup)) process.exit(0);
	throw new Error('Pocket ID layout contains a partial Home Assistant footer patch; refusing to build');
}
if (importCount !== 1 || renderCount !== 1) {
	throw new Error(`Unsupported Pocket ID layout: expected one import and one child-render anchor (got ${importCount}/${renderCount})`);
}

fs.mkdirSync(path.dirname(targetComponentPath), { recursive: true });
fs.copyFileSync(sourceComponentPath, targetComponentPath);
layout = layout.replace(importAnchor, `${importAnchor}\n${componentImport}`);
layout = layout.replace(renderAnchor, `${renderAnchor}\n${footerMarkup}`);
fs.writeFileSync(layoutPath, layout);
