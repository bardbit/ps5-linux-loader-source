# ps5-linux-loader-source

A [Payload Manager](https://github.com/itsPLK/ps5-payload-manager) source that follows the
ps5-linux-loader build attached to [abrocoma/PS5-CachyOS](https://github.com/abrocoma/PS5-CachyOS/releases)
releases (official [ps5-linux-loader](https://github.com/ps5-linux/ps5-linux-loader) built from `main`,
firmware 3.00-13.60).

Add this URL in Payload Manager → Sources:

```
https://raw.githubusercontent.com/bardbit/ps5-linux-loader-source/main/repo.json
```

No binary is stored here. `repo.json` links to the author's release asset and carries its sha256;
`gen.py` rewrites it once a day (GitHub Actions) when a release with a new loader build appears.
All credit for the loader goes to the ps5-linux team and to abrocoma for the build.
