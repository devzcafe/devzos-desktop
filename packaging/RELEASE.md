# devzOS-er update charar niyom

## Ekbar korte hobe
1. GitHub-e **public** repo banan: `devzcafe/packages`, "Add a README file" tik diye.
2. Key banan (nijer computer-e, ekbar): `packaging/new-key.sh`. Gopon file jabe `~/devzos-keys`-e.
3. `~/devzos-keys` folder-er copy duita alada jaygay rakhun (pendrive, password manager). Harale purono computer-e ar update pathano jabe na. Karo hate gele she shob devzOS computer-e program pathate parbe. Kokhono commit, email ba chat-e deben na.
4. `packages` repo > Settings > Deploy keys > Add: `deploy-key-public.txt`-er lekha, **Allow write access** tik diye.
5. `devzos-desktop` repo > Settings > Secrets and variables > Actions > New repository secret, duita:
   - `APT_SIGNING_KEY`: `APT_SIGNING_KEY.txt`-er puro lekha
   - `PACKAGES_DEPLOY_KEY`: `PACKAGES_DEPLOY_KEY.txt`-er puro lekha
6. `packages` repo > Settings > Pages > Deploy from a branch > `main`, `/ (root)`.
7. `packaging/devzos-archive.asc` (public key) commit ar push korun.

## Protibar notun version
1. `packaging/changelog`-er upore notun version ar ki bodleche likhun. Number barate hobe.
2. Push korun, Build shobuj howa porjonto dekhun.
3. Actions > Release > Run workflow > `testing`. Nijer computer-e dekhun.
4. Thik thakle abar, `stable`. Tokhon shobai pabe: Settings > Updates.

Prothom `stable` charar **por** ISO banaben. Tar age source-er thikana khali, tai apt error dekhabe.

## Nijer computer-e testing
`/etc/apt/sources.list.d/devzos.sources`-e `Suites: testing`.

## Key churi hole
Shathe shathe duita secret ar deploy key GitHub theke muchun, jate notun kichu chara na jay. Tarpor notun key lagbe, ar protita computer-e hate notun package.
