
name: VLESS SOCKS Auto Update

on:
  schedule:
    - cron: "0 */6 * * *"
  workflow_dispatch:

permissions:
  contents: write

concurrency:
  group: vless-socks-update
  cancel-in-progress: false

jobs:
  update:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build subscription
        run: python sub2/fetch_sub2.py

      - name: Commit subscription
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add sub2/vless-socks.txt
          git diff --cached --quiet || git commit -m "Update VLESS SOCKS subscription"

      - name: Push
        run: git push
