# nhomble/scoop-bucket

## Install

If you do not have Scoop yet, install it from a normal (not administrator)
PowerShell window:

```powershell
irm get.scoop.sh | iex
```

Then add the bucket:

```powershell
scoop bucket add nhomble https://github.com/nhomble/scoop-bucket
scoop install nhomble/skiff
```

## Available apps

| App        | Description                                                               | Source                              |
|------------|---------------------------------------------------------------------------|-------------------------------------|
| `disco`    | Music visualizer for the terminal                                         | https://github.com/nhomble/disco    |
| `fmq`      | jq for markdown frontmatter                                               | https://github.com/nhomble/fmq      |
| `skiff`    | Structured kubernetes diff                                                | https://github.com/nhomble/skiff    |
| `wsl-tray` | Tray app that shows your WSL2 distros and opens a terminal in any of them | https://github.com/nhomble/wsl-tray |

## Maintenance

Source repos bump their manifest with the [`bump`](bump/action.yml) action, after
release assets are uploaded:

```yaml
- uses: nhomble/scoop-bucket/bump@main
  with:
    manifest: <name>
    tag: ${{ github.ref_name }}
    token: ${{ secrets.SCOOP_BUCKET_TOKEN }}
```

## Testing locally

```powershell
scoop install .\bucket\skiff.json
```
