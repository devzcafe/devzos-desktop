# devzOS-er update charar niyom

## Ekbar korte hobe
1. GitHub-e **public** repo banan: `devzcafe/devzos-desktop-packages`, "Add a README file" tik diye.
2. Key banan (nijer computer-e, ekbar): `packaging/new-key.sh`. Gopon file jabe `~/devzos-keys`-e.
3. `~/devzos-keys` folder-er copy duita alada jaygay rakhun (pendrive, password manager). Harale purono computer-e ar update pathano jabe na. Karo hate gele she shob devzOS computer-e program pathate parbe. Kokhono commit, email ba chat-e deben na.
4. `devzos-desktop-packages` repo > Settings > Deploy keys > Add: `deploy-key-public.txt`-er lekha, **Allow write access** tik diye.
5. `devzos-desktop` repo > Settings > Secrets and variables > Actions > New repository secret, duita:
   - `APT_SIGNING_KEY`: `APT_SIGNING_KEY.txt`-er puro lekha
   - `PACKAGES_DEPLOY_KEY`: `PACKAGES_DEPLOY_KEY.txt`-er puro lekha
6. `devzos-desktop-packages` repo > Settings > Pages > Deploy from a branch > `main`, `/ (root)`.
7. `packaging/devzos-archive.asc` (public key) commit ar push korun.

## Notun version charar niyom
`main`-e push korlei hoy. GitHub build kore, khali Debian-e install kore dekhe, thik thakle shob devzOS computer-er jonno chhare. Kono test fail korle kichu jay na.

- Version nijei bare: `1.0.2+41`, `1.0.2+42`. Boro bodoler shomoy `packaging/changelog`-er upore notun number likhun.
- Computer gulo dine ekbar nijei install kore. Ekhoni chaile: Settings > Updates > Check again.
- Push korle shobai pay. Age nijer computer-e dekhte chaile onno branch-e kaj korun, `main`-e pore anun.
- Shudhu `.md` ba `iso/` bodlale notun version jay na.

## ISO
Shudhu boro version-e (1 theke 2) lage. Actions > ISO > Run workflow. Title ar release notes nije theke boshe: lekha `iso-notes.md` theke, notun ki ache `changelog` theke. Shesh hole Releases-e draft hishebe thake. Prothom release-er **por** banaben, tar age update-er thikana khali.
Protibar notun ISO lagbe na: purono ISO diye setup dileo computer notun version niye ney.

## Nijer computer-e testing
`/etc/apt/sources.list.d/devzos.sources`-e `Suites: testing`.

## Key churi hole
Shathe shathe duita secret ar deploy key GitHub theke muchun, jate notun kichu chara na jay. Tarpor notun key lagbe, ar protita computer-e hate notun package.
