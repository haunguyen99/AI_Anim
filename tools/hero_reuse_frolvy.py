"""Bước `dung` của tools/hero_reuse.py: Build Rig và gắn bộ xương + skin của hero cũ trong một Frolvy TRỐNG, cổng riêng.
Phần `inside` chạy trong Frolvy (không có numpy); `run` chạy ngoài, gọi qua cổng MCP. Trình tự rút từ 2 hero làm tay (2026-12-22, 2026-12-24)."""
import json, math, os, shutil, socket, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(globals().get("__file__", "."))); ROOT = os.path.dirname(HERE)   # trong Frolvy không có __file__


def run(a):
    if a.port in (9877, 9878): sys.exit("Cổng 9877 / 9878 là cửa sổ đang dùng của người khác: mở Frolvy riêng ở cổng khác.")
    s = socket.socket(); s.settimeout(1)
    if s.connect_ex(("127.0.0.1", a.port)): sys.exit(f"Không có Frolvy ở cổng {a.port}. Mở: systemd-run --user --unit=frolvy-hero --setenv=DISPLAY=$DISPLAY --setenv=XAUTHORITY=$XAUTHORITY --setenv=DCC_MCP_PORT={a.port} /opt/frolvy/Frolvy")
    s.close()
    out, dst = os.path.abspath(a.out), os.path.abspath(a.save)
    if os.path.exists(dst): sys.exit(f"Đã có {dst}: đặt tên mới, không ghi đè.")
    fit = [f for f in os.listdir(out) if f.endswith(".fvfit")]
    if len(fit) != 1 or not os.path.isfile(os.path.join(out, "skin.json")): sys.exit(f"Thiếu kết quả `chep` trong {out}.")
    tmp = os.path.join(tempfile.gettempdir(), f"hero_reuse_{int(time.time())}.fv").replace("\\", "/")   # Frolvy chỉ ghi được vào thư mục tạm
    cfg = {"out": out, "fit": os.path.join(out, fit[0]), "tmp": tmp, "root": ROOT}
    sys.path.insert(0, HERE); import frolvy_port
    code = f"CFG = {cfg!r}\nexec(open({os.path.abspath(__file__)!r}, encoding='utf-8').read())\ninside(api, CFG)\n"
    print(f"Đang dựng trong Frolvy cổng {a.port}, khoảng 1-3 phút...", flush=True)
    if os.name == "nt": res = frolvy_port.call(a.port, code)
    else:   # Linux: Frolvy-mcp nằm trong gói cài, frolvy_call.py biết chỗ và cho chạy quá 120 s
        res = subprocess.run([sys.executable, "-I", os.path.join(HERE, "frolvy_call.py"), str(a.port), "-", "--timeout", "1800"], input=code, capture_output=True, text=True, encoding="utf-8").stdout.strip()
    if frolvy_port.show(res) or not os.path.isfile(tmp): sys.exit("CHƯA XONG: xem dòng lỗi ở trên, không có file nào được giao.")
    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.move(tmp, dst); print("Đã lưu", dst)
    if "CÓ LỖI" in res: sys.exit("Rig có lỗi ở trên: sửa trước khi dùng.")


# ------------------------------------------------------------------ trong Frolvy
def inside(api, cfg):
    sys.path[:0] = [cfg["root"] + "/.claude/skills/frolvy_rig/scripts", cfg["root"] + "/.claude/skills/frolvy_auto_rig/scripts"]
    import auto_rig as A, ctl_rings as CR
    R = A.R
    assert not api.ls("Object") and not api.ls("Joint"), "Cửa sổ này đang có cảnh, không đụng vào: mở một Frolvy trống ở cổng khác."
    X = json.load(open(cfg["out"] + "/xuong.json", encoding="utf8")); S = json.load(open(cfg["out"] + "/skin.json", encoding="utf8"))
    # 1. nhập ĐỦ mesh trước khi Build (nhập sau khi có rig thì skin về 0, Frolvy 0.9.101)
    owner = {}
    for f in S["files"]:
        b = set(api.ls("Object")); api.import_file(f); stem = os.path.splitext(os.path.basename(f))[0]
        names = [n for n in S["mesh"] if n.startswith(stem + "/")]; grids = {n: grid(S["mesh"][n]["P"]) for n in names}
        top = max(p[1] for n in names for p in S["mesh"][n]["P"]); new = sorted(set(api.ls("Object")) - b)
        assert new, "Không nhập được " + f
        api.select(new); api.freeze_transform(); api.select([])
        h = max(max(api.mesh_data(o)["positions"][1::3]) for o in new); k = next((v for v in (1, .01, 100) if abs(h * v / top - 1) < .01), None)
        assert k, f"{stem} vào Frolvy cao {h:.3f}, đúng phải {top:.3f} m: file FBX sai tỉ lệ, xuất lại rồi chạy `chep` lại."
        if k != 1:                                               # FBX ghi mét với đơn vị 100, hoặc cm: đưa đỉnh về mét trước khi có rig
            for o in new: d = api.mesh_data(o); assert api.set_vertex_positions(d["vertices"], [x * k for x in d["positions"]]), o
            print(f"{stem}: đổi về mét (×{k})")
        for o in new:
            P = trip(api.mesh_data(o)["positions"]); best = max(names, key=lambda n: sum(find(grids[n], p) is not None for p in P[::7]))
            ids = [find(grids[best], p) for p in P]; assert None not in ids, f"{o}: {ids.count(None)} đỉnh không khớp skin.json, chạy `chep` lại từ đúng file này."
            t = "".join(c if c.isalnum() or c == "_" else "_" for c in best.replace("/", "_")); assert api.rename(o, t), o; owner[t] = (best, ids)
    # 2. Build Rig từ fit
    assert api.load_fit_skeleton(cfg["fit"]), "Không nạp được fit"
    if X["twist"]: api.add_attr("Elbow", "twistJoints", 1, 0, 10, "int", "", False)
    moves = A.build(api, one_side=tuple(X["mot_ben"]), prop_side=X["ben"])
    # 3. bộ xương hero (tên, cha, hướng trục y nguyên) theo DEF
    T = X["khop"]; have = set(api.ls()); of = {}
    for n, _, _, d in T: of.setdefault(d, n)                       # khớp hero mang vai của khớp fit (vd Weapon)
    R.zero_controls(api); chain = {n + s for n, _, ss in X["them"] for s in ss}
    for n, p, ss in X["them"]:                                   # chuỗi thêm: khớp xuất cùng tên, vị trí và hướng lấy từ DEF
        for s in ss:
            d = f"DEF_{n}{s}"; assert d in have, f"Build thiếu {d}"
            q = next((x for x in (p + s, p + "_M", of.get(f"DEF_{p}{s}")) if x in {t[0] for t in T}), None); assert q, f"{n}{s}: không có cha {p}"
            w = api.world_matrix(d); u = unit([[w[0], w[4], w[8]], [w[1], w[5], w[9]], [w[2], w[6], w[10]]]); T.append([n + s, q, [u[k] + [w[12 + k]] for k in range(3)], d])
    M4 = {n: M for n, _, M, _ in T}
    miss = sorted({d for *_, d in T if d not in have}); assert not miss, f"Build thiếu khớp điều khiển {miss}"
    for n, p, M, _ in T:
        assert n not in have, f"trùng tên {n}"
        api.select([p] if p else []); j = api.create_joint(); assert api.rename(j, n), n
        r = [row[:3] for row in M[:3]]; t = [row[3] for row in M[:3]]
        pr = [row[:3] for row in M4[p][:3]] if p else [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; pt = [row[3] for row in M4[p][:3]] if p else [0, 0, 0]
        pr, r = unit(pr), unit(r); lt = [sum(pr[k][i] * (t[k] - pt[k]) for k in range(3)) for i in range(3)]
        api.set_transform(n, lt, [0, 0, 0], [1, 1, 1]); api.set_joint_orient(n, *euler([[sum(pr[k][i] * r[k][j] for k in range(3)) for j in range(3)] for i in range(3)]))
        for _ in range(4):                                       # kênh xoay còn dư sau set_joint_orient
            api.set_transform(n, lt, [0, 0, 0], [1, 1, 1])
            if max(abs(api.get_attr(n + "." + c)) for c in ("rx", "ry", "rz")) < 1e-4: break
            for c in ("rz", "ry", "rx"): api.set_attr(n + "." + c, 0.0)
        api.set_joint_radius(n, .012)

    def drift():
        e, a = 0, 0
        for n, _, M, _ in T:
            w = api.world_matrix(n); e = max(e, math.dist(w[12:15], [M[i][3] for i in range(3)])); q = unit([[w[0], w[4], w[8]], [w[1], w[5], w[9]], [w[2], w[6], w[10]]]); r = unit([x[:3] for x in M[:3]])
            a = max(a, max(abs(q[i][k] - r[i][k]) for i in range(3) for k in range(3)))
        return e * 1000, a
    for n, _, _, d in T:
        api.select([d, n]); assert api.constrain("parent", True), f"không ràng buộc được {n} theo {d}"
    api.select([])
    # 4. cỡ control theo tỉ lệ thân (vũ khí dài làm phình vòng control)
    k = [M[1][3] for n, _, M, _ in T if n == "Head_M"][0] / 1.3257
    CR.apply(api, {**{c: .86 * k for c in ("CTL_RootX_M", "CTL_Spine1_M", "CTL_Chest_M", "CTL_IKMid_M", "CTL_IKChest_M", "CTL_Neck_M", "CTL_Head_M")}, **{c: v * k for c, v in
             {"CTL_Shoulder_*": .24, "CTL_Elbow_*": .19, "CTL_Wrist_*": .19, "CTL_Hip_*": .30, "CTL_Knee_*": .25, "CTL_Ankle_*": .21, "CTL_Toes_*": .17, "CTL_MiddleFinger1_*": .13, "CTL_MiddleFinger2_*": .11, "CTL_Weapon_*": .16}.items()}}); CR.tidy(api)
    # 5. bind + weight
    R.zero_controls(api); api.set_frame(3); api.set_frame(0)
    top = {n for n, p, _, _ in T if p is None}; used = {j for m in S["mesh"].values() for w in m["W"] for j, _ in w}
    J = [n for n, *_ in T if n not in top and not n.startswith(("HeadEnd", "ToesEnd"))]
    assert used <= set(J), f"skin dùng khớp không có trong rig: {sorted(used - set(J))}"
    for o, (m, ids) in owner.items():
        api.select([o]); assert api.bind_skin(J), o; g = api.mesh_data(o)["vertices"]
        assert api.set_skin_weights(g, [[(j, w) for j, w in S["mesh"][m]["W"][i]] for i in ids]), o
    api.select([]); worst = 0
    for o, (m, ids) in owner.items():
        for g, i in zip(api.mesh_data(o)["vertices"], ids):
            d = dict(api.vertex_weights(g)); worst = max(worst, max(abs(d.get(j, 0) - w) for j, w in S["mesh"][m]["W"][i]))
    # 6. lưu, mở lại, kiểm
    e0 = drift(); assert api.save_scene(cfg["tmp"]), "không lưu được " + cfg["tmp"]; assert api.open_scene(cfg["tmp"]), "không mở lại được"
    rest = {o: trip(api.mesh_data(o, True)["positions"]) for o in owner}; bind = max(math.dist(p, q) for o in owner for p, q in zip(trip(api.mesh_data(o)["positions"]), rest[o])) * 1000
    print(f"Khớp: {len(T)} ({len(T) - len(chain)} của hero, {len(chain)} thêm), lệch vị trí {e0[0]:.3f} mm, lệch hướng {e0[1]:.5f}; mở lại {drift()[0]:.3f} mm")
    print(f"Skin: ghi rồi đọc lại lệch {worst:.5f}; tư thế gốc sau khi mở lại lệch {bind:.3f} mm")
    print("Thử control:"); dead = []
    for c, at, v in (("CTL_Shoulder_R", "rz", 30), ("CTL_Elbow_L", "ry", 40), ("CTL_Hip_L", "rx", -40), ("CTL_Head_M", "ry", 30), ("CTL_RootX_M", "ty", -.1)):
        if c not in api.ls(): dead.append(c + " (không có)"); continue
        old = api.get_attr(f"{c}.{at}"); sw = {"Shoulder": "Arm", "Elbow": "Arm", "Hip": "Leg"}.get(c.split("_")[1]); sw = sw and f"CTL_{sw}Switch_{c[-1]}.fkIk"; was = api.get_attr(sw) if sw else None
        if sw: api.set_attr(sw, 0)
        api.set_attr(f"{c}.{at}", v); api.set_frame(3); api.set_frame(0)
        far = {o: [math.dist(p, q) for p, q in zip(trip(api.mesh_data(o, True)["positions"]), rest[o])] for o in owner}; n = sum(x > .001 for d in far.values() for x in d)
        api.set_attr(f"{c}.{at}", old)
        if sw: api.set_attr(sw, was)
        api.set_frame(3); api.set_frame(0); print(f"  {c}: {n} đỉnh đi theo, xa nhất {max(max(d) for d in far.values()) * 100:.1f} cm")
        if not n: dead.append(c)
    back = max(math.dist(p, q) for o in owner for p, q in zip(trip(api.mesh_data(o, True)["positions"]), rest[o])) * 1000
    bad = [t for t, x in ((f"khớp lệch {e0[0]:.2f} mm", e0[0] > .1), (f"tư thế gốc lệch {bind:.2f} mm", bind > .1), (f"weight lệch {worst:.4f}", worst > 1e-3), (f"control không ăn: {dead}", dead), (f"thử xong không về gốc, lệch {back:.2f} mm", back > .1), ("Build báo rig không chạy", not moves)) if x]
    print("KẾT QUẢ:", "đạt" if not bad else "CÓ LỖI: " + "; ".join(bad))


def trip(p): return [p[i:i + 3] for i in range(0, len(p), 3)]


def grid(P, c=.002):
    g = {}
    for i, p in enumerate(P): g.setdefault(tuple(math.floor(x / c) for x in p), []).append((i, p))
    return g


def find(g, p, c=.002, tol=2e-4):
    k = [math.floor(x / c) for x in p]; b = min(((math.dist(p, q), i) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for i, q in g.get((k[0] + x, k[1] + y, k[2] + z), ())), default=(9, None))
    return b[1] if b[0] < tol else None


def unit(r):
    n = [math.sqrt(sum(r[i][k] ** 2 for i in range(3))) for k in range(3)]
    return [[r[i][k] / n[k] for k in range(3)] for i in range(3)]


def euler(r):
    """Ma trận -> độ, thứ tự Rz Ry Rx; cos(ry) ~ 0 thì đặt rz = 0."""
    y = math.asin(max(-1, min(1, -r[2][0])))
    x, z = (math.atan2(r[2][1], r[2][2]), math.atan2(r[1][0], r[0][0])) if abs(math.cos(y)) > 1e-3 else (math.atan2(-r[1][2], r[1][1]), 0)
    return [math.degrees(v) for v in (x, y, z)]
