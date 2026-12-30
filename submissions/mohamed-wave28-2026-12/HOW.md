Construction: Generalized direct product with disjoint constant rows (`product-ctj-1`, Colbourn and Torres-Jimenez 2013, Corollary 4.3), using general prefix-column truncation (`columns`) across stored PCA/product/Bose/MOLS/tabu arrays (including newly merged strength-2 submissions) to expose larger mutually disjoint row cliques `d(k') > d(k)`, with 2-factor (`A x B`), nested 3-factor (`A x (B x C)`) trees across 48 strength-2 covering-array certificates (`v = 4, 7, 9, 15, 16`).

Built from: Counted VERIFIED strength-2 arrays stored in `table/arrays/` (referenced by exact canonical `array_sha256` inside each `.cert.json` certificate; zero Torres-Jimenez ingredients).

Who made each starting array:
- Christopher Smolen: `CA_255_2_18_15.txt`, `CA_256_2_17_16.txt`, `CA_288_2_19_16.txt`, `CA_496_2_288_16.txt`, `CA_510_2_289_16.txt`, `CA_528_2_323_16.txt`, `CA_91_2_63_7.txt`
- Muhamat Mohamed and Antigravity: `CA_112_2_119_7.txt`, `CA_119_2_149_7.txt`, `CA_120_2_151_7.txt`, `CA_139_2_588_7.txt`, `CA_279_2_7310_9.txt.gz`, `CA_280_2_7320_9.txt.gz`, `CA_44_2_287_4.txt`
- Giovanni Arangio (the additive-map construction), Piyush Kumar (the idea of taking the maps as orbits of a group), Josh Means (the maps, the search and the array): `CA_394_2_66_15.txt`, `CA_400_2_66_16.txt`, `CA_411_2_67_15.txt`, `CA_421_2_68_15.txt`, `CA_432_2_69_15.txt`, `CA_442_2_67_16.txt`
- Muhamat Mohamed: `CA_133_2_506_7.txt`, `CA_134_2_517_7.txt`, `CA_144_2_84_9.txt`, `CA_207_2_756_9.txt`
- Jack Yuan: `CA_336_2_20_16.txt`, `CA_339_2_21_16.txt`, `CA_525_2_304_16.txt`
- Oleksii Kukuiev: `CA_252_2_17_15.txt`, `CA_532_2_324_16.txt`, `CA_550_2_362_16.txt`
- Josh Means: `CA_40_2_171_4.txt`, `CA_41_2_177_4.txt`
- Aaron Dwyer's CA_Database: `CA_81_2_10_9.txt`
- Bai XunDi: `CA_285_2_18_16.txt`
- Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(139; 2, 535, 7)), Bai XunDi (the post-optimisations): `CA_135_2_526_7.txt`
- Oleksii Kukuiev (the starting array CA(550; 2, 362, 16)), Bai XunDi (the post-optimisation): `CA_544_2_344_16.txt`

Program: `programs/wave28_build_certs.py` (included in this submission folder), verified with `tools/construction_cert.py` and `tools/check_constructions.py --light`.

Contributors: Muhamat Mohamed and Antigravity

AI tools used: yes

## Reproduction & Verification

```bash
python3 tools/check_constructions.py submissions/mohamed-wave28-2026-12 --light
```

## Verified Certificates (48)

| Certificate | t | v | k | N | Tree | Rows Saved | Canonical Array SHA-256 |
|---|---:|---:|---:|---:|---|---:|---|
| `CA_82_2_49077_4.cert.json` | 2 | 4 | 49077 | 82 | 2f | -1 | `2808c7dc672e21e67aaf4dcad1d4d0d73daf9eb74d6991d69845f88debd20743` |
| `CA_83_2_50799_4.cert.json` | 2 | 4 | 50799 | 83 | 2f | -1 | `eb787a71a2278a0ab2cf035f1282d6cecaf9f6d1c751c1d1ab677589c7248363` |
| `CA_86_2_82369_4.cert.json` | 2 | 4 | 82369 | 86 | 2f | -1 | `3881e4177442b5340f1b26945d661047ab23796ee363c7a612dfd9fc082b9130` |
| `CA_228_2_37044_7.cert.json` | 2 | 7 | 37044 | 228 | 2f | -1 | `bb0d6a7efcfaab22fd6f39d9a72e6c2c76b3cd988d951ccd69e7a6706f000cd7` |
| `CA_242_2_58696_7.cert.json` | 2 | 7 | 58696 | 242 | 2f | -1 | `84c3e09eecb82b4f174bc532a15a27459d31a3e6b76be2385ae5b0abb9974122` |
| `CA_243_2_60214_7.cert.json` | 2 | 7 | 60214 | 243 | 2f | -1 | `fd1dc3d6ed9f31f1683739418848daba6de6d17ef2af4c932fc89a45b3e81206` |
| `CA_250_2_75394_7.cert.json` | 2 | 7 | 75394 | 250 | 2f | -1 | `836d2307c3ce48b8731bdbc163b0a0767e23d7d13a6ffe4c50f2e75f1dd09510` |
| `CA_251_2_77033_7.cert.json` | 2 | 7 | 77033 | 251 | 2f | -1 | `bc869d9e9d99049fcf14522e8421268dec2c17dbd3a94918795f89cd6ce70157` |
| `CA_252_2_78374_7.cert.json` | 2 | 7 | 78374 | 252 | 2f | -1 | `fa151079d8bbbfcc4f1dc8e6ae3db3c2f0c2327e91be7417ac3126e12cea52ae` |
| `CA_253_2_79426_7.cert.json` | 2 | 7 | 79426 | 253 | 2f | -1 | `75fef17a0404673c8b96c8763fb81dad251946175ace5a87c7d2bc0410aeff3d` |
| `CA_254_2_80556_7.cert.json` | 2 | 7 | 80556 | 254 | 2f | -1 | `5172c37dd7760b73b9b11e033284856c62003e302d198150921281092233e329` |
| `CA_255_2_84084_7.cert.json` | 2 | 7 | 84084 | 255 | 2f | -1 | `f9f159406bb80edc7638c9e0f8b08767cc1cc95ef96e05ad6da4b0fc51a0c622` |
| `CA_256_2_87612_7.cert.json` | 2 | 7 | 87612 | 256 | 2f | -1 | `d48483d87d3b1fcf86f83d23b2d75d7178cf2be4717a22d8d2bb64556629e8e8` |
| `CA_342_2_61992_9.cert.json` | 2 | 9 | 61992 | 342 | 2f | -1 | `c0ae7e8a209c17c554cc1602440052ec6f6d7cf0c1d76fbee24d3ea20fcce0de` |
| `CA_351_2_73100_9.cert.json` | 2 | 9 | 73100 | 351 | 2f | -3 | `327fca2ef3464137ec27b7ea9901ad829c861184e70b767c6d6d16a12a1d968b` |
| `CA_354_2_73200_9.cert.json` | 2 | 9 | 73200 | 354 | 2f | -1 | `3239f16f00d3546da99ea6e68f6abcc405c5fa6bf45a694371a48e9e426aca37` |
| `CA_631_2_1088_15.cert.json` | 2 | 15 | 1088 | 631 | 2f | -13 | `a3240e04ab938cf6eb24f79db0ed2c6add9a5370eba651b413f0926970182144` |
| `CA_634_2_1188_15.cert.json` | 2 | 15 | 1188 | 634 | 2f | -13 | `ecaef6d459fc5fbf61f84bc639f5ba42411deb8bcadcc6ddecef0483688bf095` |
| `CA_651_2_1206_15.cert.json` | 2 | 15 | 1206 | 651 | 2f | -13 | `ce66f2f87ab922dd3a07ce01fb9f332667fb1779d6105475632c3e1dbf9454f0` |
| `CA_661_2_1224_15.cert.json` | 2 | 15 | 1224 | 661 | 2f | -12 | `f608eb8e09d69d8955ac6f6d9f940a41f69485fb90f89cfca6af77accef9a497` |
| `CA_672_2_1242_15.cert.json` | 2 | 15 | 1242 | 672 | 2f | -1 | `f1daa3454c3d869c74969db9fbfcef043c64d22e32221bf2b32fdfd1bf4143e5` |
| `CA_868_2_17408_15.cert.json` | 2 | 15 | 17408 | 868 | 3f | -1 | `cd56f0f0637e18aaecac7207342e7e399cc50ef5516e286d0f7211ee2b2d9b95` |
| `CA_871_2_19584_15.cert.json` | 2 | 15 | 19584 | 871 | 3f | -1 | `e53113c174c5c911df6d71c054b3cc6fc9c3e02bbc069edd71ccb61adc28e9ae` |
| `CA_874_2_21384_15.cert.json` | 2 | 15 | 21384 | 874 | 3f | -12 | `5e1e191f1a750a8c2fca79ae6d0cb882f9983fb43bb44d2cdea6d0ffa1759a60` |
| `CA_891_2_21708_15.cert.json` | 2 | 15 | 21708 | 891 | 3f | -11 | `66186acb752687a608a13fd712e89b85a72e3c8af452d81683f5440e7b8322a3` |
| `CA_901_2_22032_15.cert.json` | 2 | 15 | 22032 | 901 | 3f | -1 | `740f6d5611f8c2177a417a19efb024dae0d478ba0f993af31b02792376352bdd` |
| `CA_912_2_22356_15.cert.json` | 2 | 15 | 22356 | 912 | 3f | -2 | `77bd5d79a7fb52abae0c43ee536a1e7de833e974f485c4d41ea54a2720c4b747` |
| `CA_640_2_1088_16.cert.json` | 2 | 16 | 1088 | 640 | 2f | -14 | `91af8e0eb6c66897b6344fef7236c616fa7defb21819692ff607a652913e9f57` |
| `CA_642_2_1105_16.cert.json` | 2 | 16 | 1105 | 642 | 2f | -12 | `49bd47ffc67fe6693caf413339a2fdbd9ed745573dea05e35abfed85387e7a65` |
| `CA_646_2_1122_16.cert.json` | 2 | 16 | 1122 | 646 | 2f | -8 | `88cff317bfc7af96a32c573ea7f8737018d487f0fc2fa1b3920e08a536ae237e` |
| `CA_669_2_1170_16.cert.json` | 2 | 16 | 1170 | 669 | 2f | -14 | `8506a83e7e632e92d5a4fcc36a53a309cf067235e0e0b4f3c3546f0bcbf652ed` |
| `CA_671_2_1188_16.cert.json` | 2 | 16 | 1188 | 671 | 2f | -12 | `4164eaac885b4e12318f691b3101820d37851c8751457b2f11a0e5c56b49bc99` |
| `CA_672_2_1254_16.cert.json` | 2 | 16 | 1254 | 672 | 2f | -48 | `d0f14a4cfc7bf44ae9aecff29c1d8098a432a264cdfe09b7ca02ee455ffdb303` |
| `CA_714_2_1273_16.cert.json` | 2 | 16 | 1273 | 714 | 2f | -6 | `6e4afc5952a46654f794c74001928d177a6471770b624f9788efb1c36631bbad` |
| `CA_720_2_1320_16.cert.json` | 2 | 16 | 1320 | 720 | 2f | -14 | `9d775eb07f5c656a67ef71f298e2e56dfc9ed5beec672dd0ec505cab75287ec0` |
| `CA_723_2_1386_16.cert.json` | 2 | 16 | 1386 | 723 | 2f | -13 | `0d784bbe843638864ad635c85e534ea316bb0fe48113556abdf7077547926c31` |
| `CA_880_2_18432_16.cert.json` | 2 | 16 | 18432 | 880 | 2f | -14 | `d002a12e3e9f43b808fdfc0eef1067b238cb35f59989ad27b71e53bf6afd4cb6` |
| `CA_882_2_18720_16.cert.json` | 2 | 16 | 18720 | 882 | 2f | -12 | `70a4c16aee47b3e9bb2ea9d2a0e8112df257709918a6fa9bfc788d739e5fa0d7` |
| `CA_886_2_19008_16.cert.json` | 2 | 16 | 19008 | 886 | 2f | -8 | `530f8d6352f97ccc8014caae77183d0e95e38e6fb98583e3992d76689512bae4` |
| `CA_899_2_19074_16.cert.json` | 2 | 16 | 19074 | 899 | 2f | -19 | `fabef93114c647397172fd8a982e451e895c4ba062d577913d1f0ea74a401c76` |
| `CA_909_2_19760_16.cert.json` | 2 | 16 | 19760 | 909 | 2f | -14 | `684dcb4a7c018d6f325a71411085dfb971a9b6b14a20072426b2f9328d44e6ec` |
| `CA_911_2_20064_16.cert.json` | 2 | 16 | 20064 | 911 | 2f | -12 | `f487bfdaed3be74110613f0ed09d37e3d2636b0f1ff5e52bdc5ebba1b2272d0a` |
| `CA_912_2_21318_16.cert.json` | 2 | 16 | 21318 | 912 | 2f | -30 | `7ac7298f3f2a3e27d87b5a032ba29ef881dcfe90fcecf6924de199a9468f5622` |
| `CA_920_2_21384_16.cert.json` | 2 | 16 | 21384 | 920 | 2f | -22 | `2d5a4956b73f935ae1a97abf2f53f779228674929f32f240b58e87b77fdfe155` |
| `CA_928_2_22704_16.cert.json` | 2 | 16 | 22704 | 928 | 2f | -20 | `6a36ea3587e9e335fbc8381d535ac16322a370e7c77cfa7072ab761ee33e9e4b` |
| `CA_934_2_23465_16.cert.json` | 2 | 16 | 23465 | 934 | 2f | -14 | `61b48e47cbbacc43a02eb6626162a587859661805b5d5ef85771bd3d78bc2c88` |
| `CA_935_2_23826_16.cert.json` | 2 | 16 | 23826 | 935 | 2f | -37 | `56b8cbbb7637e02c8fec2c24631b6f37d960f80a5cb4934d5c15c3ad96170735` |
| `CA_939_2_23892_16.cert.json` | 2 | 16 | 23892 | 939 | 2f | -33 | `fd88abe191adf131ce8e39e36d364ef934cd01c51ee06814ffc4983450e6005e` |
