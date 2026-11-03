NAME = "ghost-corners"
DESCRIPTION = "Home console (AES): 1 PLAYER PLUS - the ghost piece's inside corners filled"

# The user (2026-11-02): the L, T and S / Z ghosts looked a pixel short at a corner. Patch 190's outline draws each
# cell's open sides only, so where the outline turns inward (a cell with blocks of the piece beside it on two sides
# but not between them, diagonally) the two edges only touch at a point - the corner pixel was missing. Its tiles
# table (by type and rotation) is rewritten in place with tiles that also have those corner pixels.


def apply(rom):
    import importlib.util
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("ghost190", os.path.join(here, "190_ghost.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)

    def corner_tile(edges, corners):
        px = g.edge_tile(*edges)
        top_left, top_right, bottom_left, bottom_right = corners
        for on, ys, xs in ((top_left, (0,), (0,)), (top_right, (0,), (14, 15)),
                           (bottom_left, (14, 15), (0,)), (bottom_right, (14, 15), (14, 15))):
            if on:
                for y in ys:
                    for x in xs:
                        px[y][x] = 1
        return px

    old, new = [], []
    for n in range(28):
        cells = {(i % 4, i // 4) for i in range(16) if rom.u16(g.SHAPES + 16 * n + i) >> 8}
        for c in range(4):
            for r in range(4):
                if (c, r) not in cells:
                    old.append(0x80)
                    new.append(0x80)
                    continue
                edges = tuple((c + dc, r + dr) not in cells for dc, dr in ((0, -1), (0, 1), (-1, 0), (1, 0)))
                corners = tuple((c + dc, r) in cells and (c, r + dr) in cells and (c + dc, r + dr) not in cells
                                for dc, dr in ((-1, -1), (1, -1), (-1, 1), (1, 1)))
                # (patch 190's tile: the same pixels, so the shared one)
                old.append(rom.add_sprite_tile(g.edge_tile(*edges), why="ghost piece outline", share=True))
                new.append(rom.add_sprite_tile(corner_tile(edges, corners), why="ghost piece outline, corners",
                                               share=True) if any(corners) else old[-1])
    as_bytes = lambda words: b"".join(w.to_bytes(2, "big") for w in words)
    found = [a for a in range(0x30600, len(rom.data) - len(old) * 2, 2) if rom.data[a:a + len(old) * 2] == as_bytes(old)]
    assert len(found) == 1, "patch 190's ghost tiles table: %d found" % len(found)
    rom.write(found[0], as_bytes(new), expect=as_bytes(old), why="ghost piece: its tiles, inside corners filled")
