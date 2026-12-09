// Ngati / zina · Decisions with if and else
nchito kalasi_ya_mphambu(mphambu) {
    ngati mphambu >= 75 { bwezera "A"; }
    zina ngati mphambu >= 60 { bwezera "B"; }
    zina ngati mphambu >= 50 { bwezera "C"; }
    zina { bwezera "Yesaninso · Try again"; }
}

lembani kalasi_ya_mphambu(82);
lembani kalasi_ya_mphambu(64);
lembani kalasi_ya_mphambu(30);

// Ziwerengero zogawika ndi 2 · Even numbers
i = 1;
pamene i <= 6 {
    ngati i % 2 == 0 { lembani i + " ndi nambala yofanana · is even"; }
    i += 1;
}
