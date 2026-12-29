Construction: 65 Pareto-optimal strength-2 covering-array construction certificates of kind `product-ctj-1` (57 two-factor products `A x B` and 8 nested three-factor products `A x (B x C)` via `tools/construction_cert.py`, Colbourn and Torres-Jimenez 2013, Corollary 4.3) across 14 alphabet sizes (`v = 4, 5, 6, 7, 8, 9, 10, 12, 13, 15, 16, 18, 22, 23`), improving live `table/ca_table.csv` + `table/derived.csv` bounds by up to -45 rows (`CA(1790; 2, 23125, 22)` via nested 3-factor product and `CA(990; 2, 82944, 16)` by -32 rows), with zero overlap or domination against PRs #452 and #453.

Built from (87 verified table arrays referenced directly by `array_sha256`, all with 0 don't-care entries):
- `table/arrays/CA_1035_2_575_23.txt.gz` (made by Christopher Smolen) (`N=1035`, `k=575`, `array_sha256=a1da654c7788f8741a3cdf47c084a25f22a5bfc05784d08fce1bba956815d6e5`)
- `table/arrays/CA_107_2_88_7.txt` (made by Oleksii Kukuiev) (`N=107`, `k=88`, `array_sha256=c2ea7fea7b6953475ec5c056de8445c00eb7e117da43b91af30b2a054dc523e0`)
- `table/arrays/CA_110_2_36_8.txt` (made by David Christie & Kristina Stefanitsis) (`N=110`, `k=36`, `array_sha256=85f43a1f005aeb02d517d6d9ae6598d189aba78d762d349aae35a5cc12bd911f`)
- `table/arrays/CA_112_2_111_7.txt` (made by Muhamat Mohamed) (`N=112`, `k=111`, `array_sha256=035817130c9301739542439ba260e3eb8c3bf27bf433118f2c5d3867267faf04`)
- `table/arrays/CA_119_2_29_9.txt` (made by David Christie & Kristina Stefanitsis) (`N=119`, `k=29`, `array_sha256=cbe53055b0900f90e3796e52170d1b8024972e00398495643b6e92734da08204`)
- `table/arrays/CA_120_2_80_8.txt` (made by Christopher Smolen) (`N=120`, `k=80`, `array_sha256=0cf32aa7c56a3381c8b9b907eecef376e3825e2b0bb777d3ca599a2486ed8cbe`)
- `table/arrays/CA_121_2_81_8.txt` (made by Oleksii Kukuiev) (`N=121`, `k=81`, `array_sha256=a7a56adc7729afe165dd19900d190673a0d32f9a1777d975555d801c298e8205`)
- `table/arrays/CA_123_2_140_7.txt` (made by Muhamat Mohamed) (`N=123`, `k=140`, `array_sha256=61221645d2a45d74733ef2c2e18a74fbb8569001ba023189a10dea23bd9eb75e`)
- `table/arrays/CA_133_2_506_7.txt` (made by Muhamat Mohamed) (`N=133`, `k=506`, `array_sha256=90fa7418b6e70ca76fdc39b461f5e0390747d323eb5f33604f2bf095003086bd`)
- `table/arrays/CA_135_2_100_8.txt` (made by Oleksii Kukuiev (the starting array CA(137; 2, 102, 8)), Bai XunDi (the post-optimisation)) (`N=135`, `k=100`, `array_sha256=363ae81eb3559b089aea7c9819970ed4837be2b60d7b59400374a1e3713cfdf0`)
- `table/arrays/CA_135_2_526_7.txt` (made by Christopher Smolen (the starting array CA(133; 2, 497, 7) of the table's CA(139; 2, 535, 7)), Bai XunDi (the post-optimisations)) (`N=135`, `k=526`, `array_sha256=0945eaef66982fd976640de1ca5ae5bb2ed2b33b31c9927fec08ac7a81be5142`)
- `table/arrays/CA_144_2_84_9.txt` (made by Muhamat Mohamed) (`N=144`, `k=84`, `array_sha256=d36331196a96795cbf263145394d893624551d6644321a7e55af8139df7a607f`)
- `table/arrays/CA_153_2_99_9.txt` (made by Christopher Smolen) (`N=153`, `k=99`, `array_sha256=88cc002d71f3cc22532e3abcebb646616d0468d6332b992985ade2f9b34a7141`)
- `table/arrays/CA_156_2_100_9.txt` (made by Oleksii Kukuiev) (`N=156`, `k=100`, `array_sha256=c0238100e512324060b17ac8dbf10a3db4e2e19962870c0b527ffe8000ef9b90`)
- `table/arrays/CA_162_2_1008_7.txt` (made by Muhamat Mohamed) (`N=162`, `k=1008`, `array_sha256=0248b7aa11db10061d7e9bdca7b12a3df6e79b0d1f4b9dbd0d96e1a71260c230`)
- `table/arrays/CA_169_2_14_13.txt` (made by Christopher Smolen) (`N=169`, `k=14`, `array_sha256=4c542cba1656de6454f57686e7177d74c97892f0d524aac23b022b439c1a8413`)
- `table/arrays/CA_176_2_734_8.txt` (made by Oleksii Kukuiev (the starting array CA(178; 2, 732, 8)), Bai XunDi (the post-optimisation)) (`N=176`, `k=734`, `array_sha256=8d7200f28b85fc9e9e01bb5ba279f08903a4414f000d02bfc2b7567db3103fdd`)
- `table/arrays/CA_209_2_758_9.txt` (made by Muhamat Mohamed) (`N=209`, `k=758`, `array_sha256=3437cfe6384e1270868be35dea477abc193e8676c9d1166e6b26b04e15fc92de`)
- `table/arrays/CA_211_2_15_13.txt` (made by Li Haoqian) (`N=211`, `k=15`, `array_sha256=a035b1d6fe0529367acf5710382d38be4f42c72b9e7e4c595337ea0f59afcbf8`)
- `table/arrays/CA_222_2_171_10.txt` (made by Jacob Earl) (`N=222`, `k=171`, `array_sha256=72b604dbb80cd1d3f718026042db8a1be569223df118b1c26a9cafc5d499b323`)
- `table/arrays/CA_225_2_172_10.txt` (made by M. Drake Stapleton) (`N=225`, `k=172`, `array_sha256=8cc9a8963fba9f9c418ea15a77d561f1d0f6dbf0a5cc702a1b38c047cb1ebb49`)
- `table/arrays/CA_225_2_996_9.txt` (made by Oleksii Kukuiev (the starting array CA(229; 2, 997, 9) of the table's CA(229; 2, 1004, 9)), Bai XunDi (the post-optimisations)) (`N=225`, `k=996`, `array_sha256=3aaa0a50e6f3df084797a8e03f78c704aa3e1658bfdcede10e29dda228c472a6`)
- `table/arrays/CA_227_2_173_10.txt` (made by Matt Van Horn (the starting array CA(234; 2, 172, 10) of the table's CA(228; 2, 174, 10)), Bai XunDi (the post-optimisations)) (`N=227`, `k=173`, `array_sha256=f66dd86981f8b46da7fd3e9a3745250384c9268493abf1754848dfeb4fbb9146`)
- `table/arrays/CA_227_2_997_9.txt` (made by Muhamat Mohamed) (`N=227`, `k=997`, `array_sha256=e3b23600201525676ffbf5ae45e37be2523eb979a6583052319035e43786caa0`)
- `table/arrays/CA_228_2_174_10.txt` (made by Matt Van Horn (the starting array CA(234; 2, 172, 10)), Bai XunDi (the post-optimisation)) (`N=228`, `k=174`, `array_sha256=8d2a6575ebec4dd8179d18a65ca63fd7143fa07b0b69400646407050e5af5e1f`)
- `table/arrays/CA_229_2_19_13.txt` (made by Lobb, Colbourn, Danziger, Stevens and Torres-Jimenez 2012) (`N=229`, `k=19`, `array_sha256=57fc266d4e9dbc7c6acace329308dfd3f258cc26d4326620fdfadf69ab01c5d1`)
- `table/arrays/CA_230_2_175_10.txt` (made by Matt Van Horn (the starting array CA(234; 2, 172, 10)), Bai XunDi (the post-optimisation)) (`N=230`, `k=175`, `array_sha256=616c22b610d7903091477fed92455ddb9ab32ae355a2208e6bd647ee76a47df8`)
- `table/arrays/CA_246_2_205_10.txt` (made by Oleksii Kukuiev) (`N=246`, `k=205`, `array_sha256=aa3c1246d7343b76fcc29d9193e8b1946434cbe4679d777e74eada4b770b30da`)
- `table/arrays/CA_247_2_206_10.txt` (made by Oleksii Kukuiev) (`N=247`, `k=206`, `array_sha256=63b833fc3e8a1d332cb7e5f4506d5654f67714b60cea2015c1ed82993203a891`)
- `table/arrays/CA_24_2_17_4.txt` (made by Jacob Earl) (`N=24`, `k=17`, `array_sha256=2fb80cd39f2aa845bfbfd8e613c3267a24214302a78b8c23da77c2b29fbc70e1`)
- `table/arrays/CA_255_2_18_15.txt` (made by Christopher Smolen) (`N=255`, `k=18`, `array_sha256=11524551315387018b908cb970251372ba33fbaafb635414493df8b60d10a933`)
- `table/arrays/CA_288_2_19_16.txt` (made by Christopher Smolen) (`N=288`, `k=19`, `array_sha256=54e7005fb31f68af1d17d1e9ef513ca8a95b9f1efdf66e6f3447b8c66a5421a2`)
- `table/arrays/CA_292_2_105_12.txt` (made by 김동현 (Sogang University)) (`N=292`, `k=105`, `array_sha256=e10c41d9f4e444453c7f8f4d6d0b5f09f37a1fa8bc612eaf4dc6d1e5f5654680`)
- `table/arrays/CA_293_2_106_12.txt` (made by Oleksii Kukuiev (the starting array CA(297; 2, 109, 12)), Bai XunDi (the post-optimisation)) (`N=293`, `k=106`, `array_sha256=40ffebb488b19aae857ff3609737ab43ca448e461ee1703e60a21b4bd44370f1`)
- `table/arrays/CA_312_2_226_12.txt` (made by Alexander LaVerdi and Christopher Smolen (the starting array CA(319; 2, 226, 12)), Bai XunDi (the post-optimisation)) (`N=312`, `k=226`, `array_sha256=a6df2bad560dd52afaee7e667ae7da36f3fafbe38695c102c91e84aff82f3f08`)
- `table/arrays/CA_319_2_227_12.txt` (made by Jack Yuan) (`N=319`, `k=227`, `array_sha256=a3e3658f8a93e793ff7496f3c02445a3c88143b51550011394f61afec83f8287`)
- `table/arrays/CA_325_2_195_13.txt` (made by Christopher Smolen) (`N=325`, `k=195`, `array_sha256=691d408a7b91ba1b259694035d99bb44a2b1f1a9426d8d756dae6d9a6c260bdc`)
- `table/arrays/CA_340_2_197_13.txt` (made by Oleksii Kukuiev) (`N=340`, `k=197`, `array_sha256=c6c056294716e8c38e8bf07490fbac00569ddaa189a46d5d50280ef5149b58de`)
- `table/arrays/CA_340_2_241_12.txt` (made by Matt Van Horn (the ingredient CA(186; 2, 16, 12)), Christopher Smolen (the ingredient CA(168; 2, 15, 12)), Bai XunDi (the product) (the starting array CA(342; 2, 240, 12)), Bai XunDi (the post-optimisation)) (`N=340`, `k=241`, `array_sha256=5b7d4bf520248d1b1ba2fe5f73cf0e8977155ad8228472708e67285ca1596623`)
- `table/arrays/CA_342_2_243_12.txt` (made by Muhamat Mohamed) (`N=342`, `k=243`, `array_sha256=ae62a09b55ed143b5e428adfd634c9d677b8d7b8155511f23f6df9ed91b07243`)
- `table/arrays/CA_355_2_274_12.txt` (made by Oleksii Kukuiev) (`N=355`, `k=274`, `array_sha256=f9db6898c646a6a66161b1aeda86c5ad8a949878ccfb7f60e2807aaf69fd33c6`)
- `table/arrays/CA_359_2_275_12.txt` (made by Oleksii Kukuiev) (`N=359`, `k=275`, `array_sha256=c1644e6bd628bafd403f3ec849656eec99939ebd302294f8609b255a061993e3`)
- `table/arrays/CA_360_2_21_18.txt` (made by Christopher Smolen) (`N=360`, `k=21`, `array_sha256=82d7c7b1136b82aba4eb12a21c9527adb1f4c70a0cca17961dee86ed331a603c`)
- `table/arrays/CA_36_2_89_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation)) (`N=36`, `k=89`, `array_sha256=35d43d955d25bc50a97cdf6c0ca77487b806ec207bde0f10c8d3e3408762f884`)
- `table/arrays/CA_38_2_99_4.txt` (made by Christopher Smolen (the starting array CA(37; 2, 72, 4)), Bai XunDi (the post-optimisation)) (`N=38`, `k=99`, `array_sha256=a6f37b95cf777859a65a55cc27458e2a897d0edfc3cfff8c37a80a5b08750cfc`)
- `table/arrays/CA_400_2_34_16.txt` (made by David Christie & Kristina Stefanitsis) (`N=400`, `k=34`, `array_sha256=6c1ba8ea3734772255c9c6f8891f0b952fdb984a7eaa138f7d8226f863ac93ec`)
- `table/arrays/CA_40_2_171_4.txt` (made by Josh Means) (`N=40`, `k=171`, `array_sha256=37a2d9a00ff1f5384e574efb19b69c0e7ea81234f3824a3b42ae014c90c0104d`)
- `table/arrays/CA_41_2_177_4.txt` (made by Josh Means) (`N=41`, `k=177`, `array_sha256=c66f79de9f1584a375b2e45f1499afce2cc6eb7d288329a05620cbe55089b1ed`)
- `table/arrays/CA_426_2_66_15.txt` (made by Josh Means) (`N=426`, `k=66`, `array_sha256=cf4fe49d92304c1cb06321e3843766c401c101fb79bdce36f837ca664de8be44`)
- `table/arrays/CA_42_2_8_6.txt` (made by Oleksii Kukuiev) (`N=42`, `k=8`, `array_sha256=67915fc87237d580cb6ed2e56245a3befb4128ab5f57ada5d9f1384608b39abf`)
- `table/arrays/CA_433_2_67_15.txt` (made by Josh Means) (`N=433`, `k=67`, `array_sha256=37754caa98635bb575a74f0cdbd47adb508441bd5ccca8d7bcc89dae002fb4a6`)
- `table/arrays/CA_43_2_191_4.txt` (made by Josh Means) (`N=43`, `k=191`, `array_sha256=fafcb214f23551236fa20451527892d1cf3f9a6ffc23151b7da1596beedc6da8`)
- `table/arrays/CA_443_2_68_15.txt` (made by Josh Means) (`N=443`, `k=68`, `array_sha256=3aa1507ccfce9dd414f3fa9fca931dadaac1e496c264ca73865e57fb7f5eb69f`)
- `table/arrays/CA_448_2_67_16.txt` (made by Josh Means) (`N=448`, `k=67`, `array_sha256=7ba4462457376a4a004335fe775e282766cf48a47ee889b7a7a365595132b45b`)
- `table/arrays/CA_45_2_35_5.txt` (made by Christopher Smolen) (`N=45`, `k=35`, `array_sha256=aa7fbba6ca0fd50c1eff244dc731a5696d574d76ffca38b29e33200dbebb8200`)
- `table/arrays/CA_47_2_39_5.txt` (made by O. Uğur) (`N=47`, `k=39`, `array_sha256=223d17617c6d933ac230e7176de3cd83a5111c30eb9e055daee6405438074bcd`)
- `table/arrays/CA_481_2_2717_13.txt.gz` (made by Christopher Smolen) (`N=481`, `k=2717`, `array_sha256=c927d6c5e03cdeac656659f0bcb99c95f0347dd4da8078c7e3a671124f65e54e`)
- `table/arrays/CA_484_2_2718_13.txt.gz` (made by Oleksii Kukuiev) (`N=484`, `k=2718`, `array_sha256=6453b3eb0f6897abd936f61a3c938def1e0e0224737240b31572ab6765e6d914`)
- `table/arrays/CA_487_2_2719_13.txt.gz` (made by Oleksii Kukuiev) (`N=487`, `k=2719`, `array_sha256=f2572260892a6319c22b896b307105c0261c35d1fc58208b272532a787d03595`)
- `table/arrays/CA_490_2_2720_13.txt.gz` (made by Oleksii Kukuiev) (`N=490`, `k=2720`, `array_sha256=0d06478b4bf5517ac18792e88abb1c52d77fd44ce9f4988b3d0ca17c2a498c23`)
- `table/arrays/CA_491_2_2721_13.txt.gz` (made by Oleksii Kukuiev) (`N=491`, `k=2721`, `array_sha256=dcc178853c7b26450538bad96e29ee4b6603d84c412f9c28a46dca79bd95b4aa`)
- `table/arrays/CA_492_2_2730_13.txt.gz` (made by Christopher Smolen) (`N=492`, `k=2730`, `array_sha256=e09ffb1c6d11a20a0ae02db81b43ae37e9f3d55055dfc46611156a5c3c019943`)
- `table/arrays/CA_496_2_288_16.txt` (made by Christopher Smolen) (`N=496`, `k=288`, `array_sha256=6b6602208545b7e6ed543141a58923efb7f398ddc39988d2747573b71863d636`)
- `table/arrays/CA_510_2_289_16.txt` (made by Christopher Smolen) (`N=510`, `k=289`, `array_sha256=b5e74bb2b3e6f22d780315231b4c9cfb4800c6c6d609906fe0dfefcfb9b6f168`)
- `table/arrays/CA_511_2_30_18.txt` (made by Christopher Nelson) (`N=511`, `k=30`, `array_sha256=efae50628311c238d585cf5b955748dcdea55541458b430c748d0ac8d9f1d859`)
- `table/arrays/CA_528_2_25_22.txt` (made by Christopher Smolen) (`N=528`, `k=25`, `array_sha256=a9cefee8db5c65e1729e1608624f7a93295edffc86f8aa2634d62e10bab6850f`)
- `table/arrays/CA_528_2_323_16.txt` (made by Christopher Smolen) (`N=528`, `k=323`, `array_sha256=c3c7d9c427460798767cfebf6d10202d986b262f276d31cd0ca5e51736a4e5ba`)
- `table/arrays/CA_52_2_863_4.txt` (made by Muhamat Mohamed) (`N=52`, `k=863`, `array_sha256=4b4e510c8b3ffadeb0c68bd368510f430d53346a47bab64a06e8b3b22db4b3f0`)
- `table/arrays/CA_532_2_324_16.txt` (made by Oleksii Kukuiev) (`N=532`, `k=324`, `array_sha256=bf3f9ec042f8988a896945003dd6b9b6db3507c6114f884520c6fa347cf61cc4`)
- `table/arrays/CA_630_2_57_18.txt` (made by Oleksii Kukuiev) (`N=630`, `k=57`, `array_sha256=989728f3b77fa8e8a6d640bd1a33467eefdec29da1011110e63277d6624277fc`)
- `table/arrays/CA_656_2_148_18.txt` (made by Oleksii Kukuiev) (`N=656`, `k=148`, `array_sha256=b0b148cfd3a2a5d4e4ca399eee359159b1ba0c42328623f7c45a76d5a8bd68ec`)
- `table/arrays/CA_66_2_225_5.txt` (made by Muhamat Mohamed) (`N=66`, `k=225`, `array_sha256=10d1aecec41ff57aa3b56395f50b211c15fb600da2e89ba1166c510a864274a5`)
- `table/arrays/CA_67_2_230_5.txt` (made by Muhamat Mohamed) (`N=67`, `k=230`, `array_sha256=d39fca910f5be1483e3410168ff4798dd256104438f9959db2f9a06d8b6a6db1`)
- `table/arrays/CA_67_2_5436_4.txt` (made by Muhamat Mohamed) (`N=67`, `k=5436`, `array_sha256=2e7e1926fd2019fc12df1d79ead209cf61c1651f66225572c7997aeb2c5e0db6`)
- `table/arrays/CA_68_2_240_5.txt` (made by Muhamat Mohamed) (`N=68`, `k=240`, `array_sha256=83e3e062611f04b27490bcd743b100200340152f310dd6147f7755748a51090a`)
- `table/arrays/CA_696_2_441_18.txt` (made by Oleksii Kukuiev (the starting array CA(702; 2, 442, 18)), Bai XunDi (the post-optimisation)) (`N=696`, `k=441`, `array_sha256=87da7d7ba6a7339ac600aa1397fcfc66a49c43cfbba7929a01d978a2ba858fff`)
- `table/arrays/CA_69_2_252_5.txt` (made by Christopher Smolen) (`N=69`, `k=252`, `array_sha256=c5c8d9a68eea0a6ac3fd057a9c4e990521e5bcc976b897a81b65d0b4ac1e53c5`)
- `table/arrays/CA_702_2_442_18.txt` (made by Oleksii Kukuiev) (`N=702`, `k=442`, `array_sha256=c8773a67fc89fbe06a20b5556323092bdb98928acfdcec489420c6e04e40a2d4`)
- `table/arrays/CA_778_2_37_22.txt` (made by Christopher Nelson) (`N=778`, `k=37`, `array_sha256=85c04132ef2f2109f92c35a0148f5c602f637ea9849a19466d75060cabe9db58`)
- `table/arrays/CA_820_2_39_22.txt` (made by Christopher Nelson) (`N=820`, `k=39`, `array_sha256=83f47b548096d732008efcb3d22fc65d371ee5b304fe0639bdbca5d30f2a861d`)
- `table/arrays/CA_86_2_1302_5.txt` (made by Muhamat Mohamed) (`N=86`, `k=1302`, `array_sha256=d42dfb83b97000888d01ad1e60d0482bf4b422c8d4a14874d1835ca6e70ac2e6`)
- `table/arrays/CA_88_2_1474_5.txt` (made by Muhamat Mohamed) (`N=88`, `k=1474`, `array_sha256=6978489a0d8a25dfec88d608662d2619ed837074f9fd744bb9da2211b00cce52`)
- `table/arrays/CA_904_2_126_23.txt` (made by Josh Means) (`N=904`, `k=126`, `array_sha256=c12f7d45e0dc03c94c5513b1f94c40db3d83a9dd6ae69393a4bc271a14b78606`)
- `table/arrays/CA_91_2_63_7.txt` (made by Christopher Smolen) (`N=91`, `k=63`, `array_sha256=4c0654a514da6824d3de2f09ed43a84765a79b3608b581bbfffe313d60de4ee2`)
- `table/arrays/CA_92_2_18_8.txt` (made by David Christie & Kristina Stefanitsis) (`N=92`, `k=18`, `array_sha256=e6196733d17f6905b3c65a0ce219b5925a51308d67bf82db4fbb67c43de83e7a`)
- `table/arrays/CA_97_2_192_6.txt` (made by Muhamat Mohamed) (`N=97`, `k=192`, `array_sha256=cb7146ea69defa8c0857af020d40059a85677e808d73e6a1c1e7fb00d01ae26a`)
- `table/arrays/CA_97_2_71_7.txt` (made by Muhamat Mohamed) (`N=97`, `k=71`, `array_sha256=bf73a221af36ce249c42e5252668e26fab57ff75a669c34aa16a05a4ba3dc912`)

Program: `programs/wave14_build_certs.py` (standard-library Python 3 script that discovers exact pairwise-disjoint row cliques on the stored table ingredients, emits each 2-factor or nested 3-factor `construction-cert-1` JSON certificate, and verifies all 65 certificates with the official `tools/construction_cert.py`).

Contributors: Muhamat Mohamed and Antigravity (AI assistant).

AI tools used: yes

## Verification commands

From the `ca-tools` repository root:

```bash
python3 tools/check_constructions.py submissions/mohamed-wave14-2026-12 --light
```

Or verify the nested 3-factor headliner directly:

```bash
python3 tools/construction_cert.py submissions/mohamed-wave14-2026-12/CA_1790_2_23125_22.cert.json
```

## Certificates and canonical rebuilt array SHA-256 checksums (1,817,534,674 total rebuilt entries)

| Certificate | t | v | k | N | Improvement | Ingredients | Rebuilt Array SHA-256 |
|---|---:|---:|---:|---:|---|---|---|
| `CA_78_2_29241_4.cert.json` | 2 | 4 | 29241 | 78 | -1 (vs 79) | 2f: `CA_40_2_171_4.txt` (s=1) x `CA_40_2_171_4.txt` (s=1) | `8c1e43dac08f08ec3e8e0b780a30be96883439dfe922a0983256117031aa21b8` |
| `CA_81_2_32661_4.cert.json` | 2 | 4 | 32661 | 81 | -1 (vs 82) | 2f: `CA_40_2_171_4.txt` (s=1) x `CA_43_2_191_4.txt` (s=1) | `83e4028ff6389e7a285c8d3254cdd4d824389be82ba408ed32b55baeeadb4ebf` |
| `CA_84_2_49419_4.cert.json` | 2 | 4 | 49419 | 84 | -1 (vs 85) | 3f: `CA_24_2_17_4.txt` x (`CA_24_2_17_4.txt` x `CA_40_2_171_4.txt`) [outer=1+1, inner=1+1 (np=62,kp=2907)] | `ffc4f8817a191af1445a2675ab81a5162512f5fa9303819e867547415ade77f9` |
| `CA_85_2_51153_4.cert.json` | 2 | 4 | 51153 | 85 | -1 (vs 86) | 3f: `CA_24_2_17_4.txt` x (`CA_24_2_17_4.txt` x `CA_41_2_177_4.txt`) [outer=1+1, inner=1+1 (np=63,kp=3009)] | `6d7d80c4908503420a84ac511ef1c4448033e7303592ed496983a878b0a98d2a` |
| `CA_86_2_76807_4.cert.json` | 2 | 4 | 76807 | 86 | -1 (vs 87) | 2f: `CA_36_2_89_4.txt` (s=1) x `CA_52_2_863_4.txt` (s=1) | `98d2dc1079edd1e0d363c1350c464b32506d1b5fdd4bf7ef0a778d508a201de5` |
| `CA_88_2_85437_4.cert.json` | 2 | 4 | 85437 | 88 | -1 (vs 89) | 2f: `CA_38_2_99_4.txt` (s=1) x `CA_52_2_863_4.txt` (s=1) | `90def0bb48afd3b142070a632ade4db4ed7fac491e7b963ceaa907b0dbefca9f` |
| `CA_89_2_92412_4.cert.json` | 2 | 4 | 92412 | 89 | -1 (vs 90) | 2f: `CA_24_2_17_4.txt` (s=1) x `CA_67_2_5436_4.txt` (s=1) | `4f63a49f2fe6e5696f0acee143e303797323668fead8eb4fe4e19eff58b0c3fa` |
| `CA_129_2_45570_5.cert.json` | 2 | 5 | 45570 | 129 | -1 (vs 130) | 2f: `CA_45_2_35_5.txt` (s=1) x `CA_86_2_1302_5.txt` (s=1) | `cec299954b7a8a26cd87d307c13ef07c0e2cfd6f9000a2c2f466b1bd2875b4a1` |
| `CA_130_2_50625_5.cert.json` | 2 | 5 | 50625 | 130 | -4 (vs 134) | 2f: `CA_66_2_225_5.txt` (s=1) x `CA_66_2_225_5.txt` (s=1) | `4b5bb160c84c4e71feacfa06de84fcd83b9ed4018be07eccb6e829503442a782` |
| `CA_131_2_51750_5.cert.json` | 2 | 5 | 51750 | 131 | -3 (vs 134) | 2f: `CA_66_2_225_5.txt` (s=1) x `CA_67_2_230_5.txt` (s=1) | `38587cceb488da186c189b84b4ded5e7f0d85795af1cb73938992ed8907422f1` |
| `CA_132_2_54000_5.cert.json` | 2 | 5 | 54000 | 132 | -2 (vs 134) | 2f: `CA_66_2_225_5.txt` (s=1) x `CA_68_2_240_5.txt` (s=1) | `0972f65c11706898f2966936e75973b49083c1aa3db9024c6146a8eab3c6ad9f` |
| `CA_133_2_57486_5.cert.json` | 2 | 5 | 57486 | 133 | -1 (vs 134) | 2f: `CA_47_2_39_5.txt` (s=1) x `CA_88_2_1474_5.txt` (s=1) | `08cfc7b6975da47d7688d9efea56bd6d1b7df3f44ec9629bfa0734d5e766459a` |
| `CA_135_2_60480_5.cert.json` | 2 | 5 | 60480 | 135 | -1 (vs 136) | 2f: `CA_68_2_240_5.txt` (s=1) x `CA_69_2_252_5.txt` (s=1) | `0127f04db733b7314dc92f9c95d517d4ee01849d37dc5140bd4fbed8299bcd35` |
| `CA_169_2_12288_6.cert.json` | 2 | 6 | 12288 | 169 | -1 (vs 170) | 3f: `CA_42_2_8_6.txt` x (`CA_42_2_8_6.txt` x `CA_97_2_192_6.txt`) [outer=6+0, inner=6+0 (np=133,kp=1536)] | `a6459fdc8ca6f678d5d35874e249901c87ae990594825ee8cd7580384a44fdb9` |
| `CA_222_2_31878_7.cert.json` | 2 | 7 | 31878 | 222 | -6 (vs 228) | 2f: `CA_91_2_63_7.txt` (s=1) x `CA_133_2_506_7.txt` (s=1) | `481c7edc812d5903500f89f42370d820183153df041876f9d74b8bdbfcd8bf36` |
| `CA_228_2_35926_7.cert.json` | 2 | 7 | 35926 | 228 | -6 (vs 234) | 2f: `CA_97_2_71_7.txt` (s=1) x `CA_133_2_506_7.txt` (s=1) | `dfb9856f866a0181d8424c5caa0ae9b41edcbad494ab95feeadfdc7903ddba98` |
| `CA_237_2_44528_7.cert.json` | 2 | 7 | 44528 | 237 | -6 (vs 243) | 2f: `CA_107_2_88_7.txt` (s=2) x `CA_133_2_506_7.txt` (s=1) | `6648817212d8d545e0f892b17b91e9525463472bbf34e6f320496261f73ee711` |
| `CA_241_2_56166_7.cert.json` | 2 | 7 | 56166 | 241 | -6 (vs 247) | 2f: `CA_112_2_111_7.txt` (s=3) x `CA_133_2_506_7.txt` (s=1) | `618acb83a3ae39d25d5d3f22b903cd0c05a68f60b84a189af97b2dcd222d2d2a` |
| `CA_246_2_63504_7.cert.json` | 2 | 7 | 63504 | 246 | -6 (vs 252) | 2f: `CA_91_2_63_7.txt` (s=1) x `CA_162_2_1008_7.txt` (s=6) | `8f075a610b2a1241ff4b9f745ad1c0e2c5ddf38a5c796a4a6d982bc2d5f0422e` |
| `CA_251_2_73640_7.cert.json` | 2 | 7 | 73640 | 251 | -6 (vs 257) | 2f: `CA_123_2_140_7.txt` (s=7) x `CA_135_2_526_7.txt` (s=0) | `d4c26d555eea790a2356b10b410ae441e66c3bdeb1cd813f4d39d886480f2f06` |
| `CA_294_2_58720_8.cert.json` | 2 | 8 | 58720 | 294 | -5 (vs 299) | 2f: `CA_120_2_80_8.txt` (s=1) x `CA_176_2_734_8.txt` (s=1) | `9da6996b19553fe6d62e3f00031d2d320de8e54dca59980981ca435234f8e338` |
| `CA_295_2_59454_8.cert.json` | 2 | 8 | 59454 | 295 | -4 (vs 299) | 2f: `CA_121_2_81_8.txt` (s=1) x `CA_176_2_734_8.txt` (s=1) | `2748f26e409d28c286d6472b8bbc5a2d96f1fde595713861511912280b5606ed` |
| `CA_309_2_73400_8.cert.json` | 2 | 8 | 73400 | 309 | -5 (vs 314) | 2f: `CA_135_2_100_8.txt` (s=1) x `CA_176_2_734_8.txt` (s=1) | `6eb7df5ab01c2192d1f76e7fd8498ac7d3bc6992fdeb93b0bff9bbc2315022a9` |
| `CA_351_2_63672_9.cert.json` | 2 | 9 | 63672 | 351 | -7 (vs 358) | 2f: `CA_144_2_84_9.txt` (s=1) x `CA_209_2_758_9.txt` (s=1) | `881f1b9185c047dc44323645d9a5c471c5ee25ed1c6494350c2d5f44f1839fb9` |
| `CA_360_2_75042_9.cert.json` | 2 | 9 | 75042 | 360 | -7 (vs 367) | 2f: `CA_153_2_99_9.txt` (s=1) x `CA_209_2_758_9.txt` (s=1) | `5ab9e90a39ad26c34cc3215e315992909fa1be002250e91b41faa208dd942005` |
| `CA_369_2_83748_9.cert.json` | 2 | 9 | 83748 | 369 | -7 (vs 376) | 2f: `CA_144_2_84_9.txt` (s=1) x `CA_227_2_997_9.txt` (s=1) | `edac973342d73fc12fe4811e27e1488a93a09395838091228910e20aef147cd2` |
| `CA_376_2_98604_9.cert.json` | 2 | 9 | 98604 | 376 | -7 (vs 383) | 2f: `CA_153_2_99_9.txt` (s=1) x `CA_225_2_996_9.txt` (s=1) | `2db4b02518968e87b7593e07b6e305d6f4aefc240f6a663e4f259355e005d866` |
| `CA_440_2_29241_10.cert.json` | 2 | 10 | 29241 | 440 | -12 (vs 452) | 2f: `CA_222_2_171_10.txt` (s=2) x `CA_222_2_171_10.txt` (s=2) | `f0457cc31b53d6ab511262d8c7521739c12f68c632bd9e9cffa0f453689a0c7e` |
| `CA_443_2_29412_10.cert.json` | 2 | 10 | 29412 | 443 | -9 (vs 452) | 2f: `CA_222_2_171_10.txt` (s=2) x `CA_225_2_172_10.txt` (s=2) | `aeb54c227b440cfeb3201f3f5f6dfedbf286b21e628144902f0512f7aecb5328` |
| `CA_452_2_30276_10.cert.json` | 2 | 10 | 30276 | 452 | -13 (vs 465) | 2f: `CA_228_2_174_10.txt` (s=2) x `CA_228_2_174_10.txt` (s=2) | `fba3ea1c90d083302eeb9c52c071f14018360cf377997067870ae52056fb4c31` |
| `CA_454_2_30450_10.cert.json` | 2 | 10 | 30450 | 454 | -11 (vs 465) | 2f: `CA_228_2_174_10.txt` (s=2) x `CA_230_2_175_10.txt` (s=2) | `c41bcf1d9c647d5e7ba4b6e877e4d0168cfb61354f2109d04a4a60c0acf49ad3` |
| `CA_468_2_35260_10.cert.json` | 2 | 10 | 35260 | 468 | -12 (vs 480) | 2f: `CA_225_2_172_10.txt` (s=2) x `CA_246_2_205_10.txt` (s=1) | `3667fd76c1820530875905f1a9d1b19e48f4a909f22ed7d607a435f694feff77` |
| `CA_469_2_35432_10.cert.json` | 2 | 10 | 35432 | 469 | -11 (vs 480) | 2f: `CA_225_2_172_10.txt` (s=2) x `CA_247_2_206_10.txt` (s=1) | `4d69e901f635551b0766d072da16134e1d9bfa7e689a125d68069533e362dfc4` |
| `CA_470_2_35465_10.cert.json` | 2 | 10 | 35465 | 470 | -10 (vs 480) | 2f: `CA_227_2_173_10.txt` (s=2) x `CA_246_2_205_10.txt` (s=1) | `f6cd21b14aa126b472d3473c897a7944b2c91ae83e6ae52204b61cebf8e2237a` |
| `CA_592_2_23730_12.cert.json` | 2 | 12 | 23730 | 592 | -18 (vs 610) | 2f: `CA_292_2_105_12.txt` (s=9) x `CA_312_2_226_12.txt` (s=3) | `6819195e617fad9d3b6128b3425ea6abffbfb79ad226c2bf59aa16fe1b5d662f` |
| `CA_595_2_23956_12.cert.json` | 2 | 12 | 23956 | 595 | -15 (vs 610) | 2f: `CA_293_2_106_12.txt` (s=7) x `CA_312_2_226_12.txt` (s=3) | `5528c974d36e4a50e1f3bc823d8d1f4a85fefe1335914de928f981254db68678` |
| `CA_645_2_54466_12.cert.json` | 2 | 12 | 54466 | 645 | -19 (vs 664) | 2f: `CA_312_2_226_12.txt` (s=3) x `CA_340_2_241_12.txt` (s=4) | `40ccb0d87d604b47bab5d7fe3ed59961ecd9909ea77bfc06540ae9a5b9f6cc11` |
| `CA_648_2_54918_12.cert.json` | 2 | 12 | 54918 | 648 | -16 (vs 664) | 2f: `CA_312_2_226_12.txt` (s=3) x `CA_342_2_243_12.txt` (s=3) | `557ec32c04370aec7bd6092935b721534f7e85147fc34d3b9151bee643ac9d37` |
| `CA_666_2_62150_12.cert.json` | 2 | 12 | 62150 | 666 | -20 (vs 686) | 2f: `CA_312_2_226_12.txt` (s=3) x `CA_359_2_275_12.txt` (s=2) | `ac83eaa554ed18b13a80487c04d93b2f9b6fc0d74408cc84516fcd3c91a755ae` |
| `CA_669_2_62198_12.cert.json` | 2 | 12 | 62198 | 669 | -17 (vs 686) | 2f: `CA_319_2_227_12.txt` (s=3) x `CA_355_2_274_12.txt` (s=2) | `ea417520eccef054f91b4316b957923fa8fe6fdc5554ef3325e25bafa55fb2b8` |
| `CA_658_2_38220_13.cert.json` | 2 | 13 | 38220 | 658 | -27 (vs 685) | 2f: `CA_169_2_14_13.txt` (s=1) x `CA_492_2_2730_13.txt.gz` (s=2) | `14b2c11e2340a753a6efb2a4d54d68e63b5bc67aa678970fee1c747ed637257d` |
| `CA_662_2_38415_13.cert.json` | 2 | 13 | 38415 | 662 | -23 (vs 685) | 2f: `CA_325_2_195_13.txt` (s=1) x `CA_340_2_197_13.txt` (s=2) | `361d3dc815060698cc655c4bef127dae5bb6cca9ce0df10775f34a2f48bf26ed` |
| `CA_687_2_40755_13.cert.json` | 2 | 13 | 40755 | 687 | -21 (vs 708) | 2f: `CA_211_2_15_13.txt` (s=4) x `CA_481_2_2717_13.txt.gz` (s=1) | `1561eb9577e8320c1e6229a75cfd4a2ce2ac8818df05ad41975a0b0333b9f7fe` |
| `CA_710_2_51642_13.cert.json` | 2 | 13 | 51642 | 710 | -28 (vs 738) | 2f: `CA_229_2_19_13.txt` (s=1) x `CA_484_2_2718_13.txt.gz` (s=2) | `a4ea65451c5921d73f68a00ac2a33f8682f3bf5251afdca327be24961a64d5b1` |
| `CA_713_2_51661_13.cert.json` | 2 | 13 | 51661 | 713 | -25 (vs 738) | 2f: `CA_229_2_19_13.txt` (s=1) x `CA_487_2_2719_13.txt.gz` (s=2) | `134a802fdb3bf1d0ecb386bbd5699b36a40363a40fe17ebae6e958f45356a514` |
| `CA_716_2_51680_13.cert.json` | 2 | 13 | 51680 | 716 | -22 (vs 738) | 2f: `CA_229_2_19_13.txt` (s=1) x `CA_490_2_2720_13.txt.gz` (s=2) | `053189189830ceb9920327b6756775bacb249290eb0e37153cbfb83c11ad1778` |
| `CA_717_2_51699_13.cert.json` | 2 | 13 | 51699 | 717 | -21 (vs 738) | 2f: `CA_229_2_19_13.txt` (s=1) x `CA_491_2_2721_13.txt.gz` (s=2) | `b43f43cea0d8434bfcd39d5730c3a9e335bc8e2fc6b4dc0709afd11760599afb` |
| `CA_906_2_21384_15.cert.json` | 2 | 15 | 21384 | 906 | -18 (vs 924) | 3f: `CA_255_2_18_15.txt` x (`CA_255_2_18_15.txt` x `CA_426_2_66_15.txt`) [outer=15+0, inner=15+0 (np=666,kp=1188)] | `8a2e5a29618b23e82528518e1c226b03811203113bbba8bbdbbc7af2d58a886b` |
| `CA_913_2_21708_15.cert.json` | 2 | 15 | 21708 | 913 | -11 (vs 924) | 3f: `CA_255_2_18_15.txt` x (`CA_255_2_18_15.txt` x `CA_433_2_67_15.txt`) [outer=15+0, inner=15+0 (np=673,kp=1206)] | `e38323dccd8bf6231d299a98b8899387c9f033e41bcfc687f6b2802b63080027` |
| `CA_923_2_22032_15.cert.json` | 2 | 15 | 22032 | 923 | -1 (vs 924) | 3f: `CA_255_2_18_15.txt` x (`CA_255_2_18_15.txt` x `CA_443_2_68_15.txt`) [outer=15+0, inner=15+0 (np=683,kp=1224)] | `9f5f9bf84d3e9082e5a9b5a225665d0c857189d07b9d180b8786ca5cafc7564f` |
| `CA_672_2_646_16.cert.json` | 2 | 16 | 646 | 672 | -14 (vs 686) | 2f: `CA_288_2_19_16.txt` (s=16) x `CA_400_2_34_16.txt` (s=0) | `b0c2c0d5e956d0db851e5882fb2ba6c141545772be77416d4baddcd263bc7021` |
| `CA_720_2_1273_16.cert.json` | 2 | 16 | 1273 | 720 | -14 (vs 734) | 2f: `CA_288_2_19_16.txt` (s=16) x `CA_448_2_67_16.txt` (s=0) | `64f8f660424fe1207adbfc82ec3f80b245fe78894f7296e1ec23170974bfe5dd` |
| `CA_990_2_82944_16.cert.json` | 2 | 16 | 82944 | 990 | -32 (vs 1022) | 2f: `CA_496_2_288_16.txt` (s=1) x `CA_496_2_288_16.txt` (s=1) | `ca16ad3601959353d6e88386fddafdfbf7cff04b8a2c558b7e09a66b6e63f157` |
| `CA_1003_2_83232_16.cert.json` | 2 | 16 | 83232 | 1003 | -19 (vs 1022) | 2f: `CA_496_2_288_16.txt` (s=1) x `CA_510_2_289_16.txt` (s=2) | `87f1e3ea65cc763778c70aa9a06960dfae146cadd1911badc38c672773c7273a` |
| `CA_1014_2_93024_16.cert.json` | 2 | 16 | 93024 | 1014 | -30 (vs 1044) | 2f: `CA_496_2_288_16.txt` (s=1) x `CA_528_2_323_16.txt` (s=9) | `2f26ffda6d15a4a213e9244ef5d939ed723d30ed879e1e52aae9c2313d520d4d` |
| `CA_1024_2_93312_16.cert.json` | 2 | 16 | 93312 | 1024 | -20 (vs 1044) | 2f: `CA_496_2_288_16.txt` (s=1) x `CA_532_2_324_16.txt` (s=3) | `09c1a1a34ac37fb10ed84af3917148965a181fe202992e2421eda63f3fb7e314` |
| `CA_1027_2_93347_16.cert.json` | 2 | 16 | 93347 | 1027 | -17 (vs 1044) | 2f: `CA_510_2_289_16.txt` (s=2) x `CA_528_2_323_16.txt` (s=9) | `f4c46fe5ee468569fec7cc56e365eebed59cb2e1d23f21ec4259059d99c5a9d5` |
| `CA_853_2_630_18.cert.json` | 2 | 18 | 630 | 853 | -5 (vs 858) | 2f: `CA_360_2_21_18.txt` (s=18) x `CA_511_2_30_18.txt` (s=0) | `39555c9be83c07882eeb5e279ecc449d50449b712e11136f805453fe37c137c9` |
| `CA_1038_2_9261_18.cert.json` | 2 | 18 | 9261 | 1038 | -6 (vs 1044) | 2f: `CA_360_2_21_18.txt` (s=18) x `CA_696_2_441_18.txt` (s=0) | `2bea2c6a977a67914f611e1e7a747e8fdeb8fd8ff3d8658544fa6a5303cad62a` |
| `CA_1316_2_25137_18.cert.json` | 2 | 18 | 25137 | 1316 | -4 (vs 1320) | 2f: `CA_630_2_57_18.txt` (s=6) x `CA_696_2_441_18.txt` (s=4) | `90d8c60d5ac5d33472e68b5232f94dde16dcf92e8100101e8cb08e7ef05e066d` |
| `CA_1337_2_65268_18.cert.json` | 2 | 18 | 65268 | 1337 | -12 (vs 1349) | 2f: `CA_656_2_148_18.txt` (s=11) x `CA_696_2_441_18.txt` (s=4) | `472328f1009c9e54fe2595f82ca9ddb526a9258a7f6494f4319778dea846ade2` |
| `CA_1343_2_65416_18.cert.json` | 2 | 18 | 65416 | 1343 | -6 (vs 1349) | 2f: `CA_656_2_148_18.txt` (s=11) x `CA_702_2_442_18.txt` (s=4) | `6976e1ba5e494f0ffe09110e387dbedcd95206547a4799fe092b414e38083e8d` |
| `CA_1790_2_23125_22.cert.json` | 2 | 22 | 23125 | 1790 | -45 (vs 1835) | 3f: `CA_528_2_25_22.txt` x (`CA_528_2_25_22.txt` x `CA_778_2_37_22.txt`) [outer=22+0, inner=22+0 (np=1284,kp=925)] | `9e942da9c1a7c94443a951d33c59061440c154a06c8b14e4bc403198a56de23e` |
| `CA_1832_2_24375_22.cert.json` | 2 | 22 | 24375 | 1832 | -3 (vs 1835) | 3f: `CA_528_2_25_22.txt` x (`CA_528_2_25_22.txt` x `CA_820_2_39_22.txt`) [outer=22+0, inner=22+0 (np=1326,kp=975)] | `5bd79eafb3702a15c725bea2bb7a8cd87cc7b8a5626aa388e8a4a821b1314303` |
| `CA_1928_2_72450_23.cert.json` | 2 | 23 | 72450 | 1928 | -7 (vs 1935) | 2f: `CA_904_2_126_23.txt` (s=10) x `CA_1035_2_575_23.txt.gz` (s=1) | `28a637311ef7b43c63165a6bce2fafbeb35edd97e292d069d897edbdf9f8ea39` |
