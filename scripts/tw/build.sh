#!/bin/sh
# Rebuild preview/tw.css (needs: npm i tailwindcss@3.4.17 in a scratch dir; run from repo root)
npx tailwindcss -c scripts/tw/tailwind.config.js -i scripts/tw/in.css -o preview/tw.css --minify
