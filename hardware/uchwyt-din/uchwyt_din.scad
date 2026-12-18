// Uchwyt ESP12F_Relay_X4 na szynę DIN TS35 (2 sztuki na płytkę).
// Drukować NA BOKU (profil leży na stole, tak jak jest w pliku), PETG, 100% wypełnienia przy sprężynie,
// bez podpór. Każdy uchwyt idzie w poprzek szyny, pod jedną parą otworów płytki.
//
// Oś X = w poprzek szyny (+X = górny zaczep stały, -X = zatrzask sprężynowy),
// Y = od szyny do płytki, Z = wzdłuż szyny (grubość uchwytu).
// Montaż: zaczepić górny hak, docisnąć dół (zatrzask odskoczy po skosie).
// Zdejmowanie: śrubokręt w oczko na końcu suwaka, odciągnąć w dół, odchylić.

/* ---- do zmierzenia suwmiarką ---- */
hole_pitch = 80;     // rozstaw środków otworów płytki wzdłuż uchwytu (w poprzek szyny) [mm]
screw_d    = 2.7;    // otwór pod wkręt M3 samogwintujący (3.2 + nakrętka nie przewidziana)
standoff_h = 5;      // dystans płytki nad uchwytem (miejsce na luty pod spodem)

/* ---- reszta ---- */
W     = 10;          // grubość uchwytu wzdłuż szyny
H     = 16;          // wysokość belki
L     = max(92, hole_pitch + 12);   // długość belki
pad   = 8;           // podkładka pod otwór płytki (wzdłuż X)
clr   = 0.4;         // luz print-in-place

// szyna TS35: krawędzie półek na +-17.5, półka 1 mm grubości, przód szyny na y=0
rail_half = 17.5;
lip_t = 1.4; lip_y0 = -1.2;          // zaczep pod półką: y od -2.6 do -1.2
lip_in = 15.6;                        // do tego |x| sięga zaczep pod półką

xe = -L/2;                            // koniec belki od strony zatrzasku
ch_x1 = -15.2; ch_h = 10;             // kanał suwaka: x od xe do ch_x1, y 0..ch_h
sl_h = ch_h - clr; sl_x1 = ch_x1 - clr; sl_x0 = xe - 4;   // suwak wystaje 4 mm za belkę
floor_t = 1.6;                        // dno suwaka pod sprężyną
win_x0 = -42; win_x1 = -24;           // okno w suwaku na sprężynę
pil_x0 = win_x0 + clr; pil_w = 1.6;   // słupek (część belki) wchodzący w okno
leaf = 1.0; gap = 1.5;                // sprężyna zygzak

module body2d() {
  difference() {
    union() {
      translate([xe, 0]) square([L, H]);
      // stały hak (góra, +X)
      polygon([[rail_half + 0.3, 0], [rail_half + 2.3, 0], [rail_half + 2.3, lip_y0 - lip_t],
               [lip_in + 0.8, lip_y0 - lip_t], [lip_in, lip_y0 - 0.6], [lip_in, lip_y0],
               [rail_half + 0.3, lip_y0]]);
    }
    // kanał suwaka (otwarty od dołu i od końca)
    translate([xe - 1, -1]) square([ch_x1 - xe + 1, ch_h + 1]);
  }
  // słupek kotwiczący sprężynę, wisi z sufitu kanału
  translate([pil_x0, floor_t + clr]) square([pil_w, ch_h - floor_t - clr + 0.01]);
}

module slider2d() {
  difference() {
    union() {
      translate([sl_x0, 0]) square([sl_x1 - sl_x0, sl_h]);
      // zatrzask: ścianka w dół + zaczep ze skosem
      polygon([[-rail_half - 4.1, 0], [-rail_half - 2.2, 0], [-rail_half - 2.2, lip_y0],
               [-lip_in, lip_y0], [-lip_in - 0.2, lip_y0 - 0.3], [-rail_half - 1.7, lip_y0 - lip_t],
               [-rail_half - 4.1, lip_y0 - lip_t]]);
    }
    translate([win_x0, floor_t]) square([win_x1 - win_x0, sl_h]);   // okno
  }
  // sprężyna zygzak od słupka do prawej ściany okna
  sx0 = pil_x0 + pil_w; sx1 = win_x1;
  n = floor((sx1 - sx0 - gap) / (leaf + gap));
  step = (sx1 - sx0 - gap) / n;
  y0 = floor_t + clr + 0.6; y1 = sl_h - 0.8;
  for (i = [0 : n - 1]) {
    x = sx0 + gap + i * step;
    translate([x, y0]) square([leaf, y1 - y0]);
    // łączniki na przemian góra/dół
    if (i == 0) translate([sx0 - 0.01, (y0 + y1) / 2 - leaf / 2]) square([gap + 0.02, leaf]);
    else translate([x - step + leaf - 0.01, (i % 2 ? y1 - leaf : y0)]) square([step - leaf + 0.02, leaf]);
  }
  translate([sx0 + gap + (n - 1) * step + leaf - 0.01, ((n - 1) % 2 ? y0 : y1 - leaf)])
    square([sx1 - (sx0 + gap + (n - 1) * step + leaf) + 0.02, leaf]);
}

module uchwyt() {
  difference() {
    union() {
      linear_extrude(W) body2d();
      linear_extrude(W) slider2d();
      for (s = [-1, 1]) translate([s * hole_pitch / 2 - pad / 2, H - 0.01, 0]) cube([pad, standoff_h, W]);
    }
    for (s = [-1, 1]) translate([s * hole_pitch / 2, H + standoff_h + 1, W / 2])
      rotate([90, 0, 0]) cylinder(d = screw_d, h = standoff_h + 5, $fn = 24);
    // oczko na śrubokręt w końcu suwaka
    translate([sl_x0 + 2.2, sl_h / 2, -1]) cylinder(d = 2.6, h = W + 2, $fn = 24);
  }
}

uchwyt();
