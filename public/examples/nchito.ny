// Nchito · Functions with nchito and bwezera (return)
nchito wonjezera(a, b) {
    bwezera a + b;
}

nchito lalikulu(a, b) {
    ngati a > b { bwezera a; }
    bwezera b;
}

// Nchito ingathe kudziitana yokha · A function can call itself
nchito factorial(n) {
    ngati n <= 1 { bwezera 1; }
    bwezera n * factorial(n - 1);
}

lembani wonjezera(2, 3);
lembani lalikulu(7, 12);
lembani "5! = " + factorial(5);
