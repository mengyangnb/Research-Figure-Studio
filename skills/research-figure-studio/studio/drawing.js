// 061fe1850ddfc1e65529d63c36d20a8e846260f8b6af2fc84d5533579864c4bb
var _pyfunc_abs = Math.abs;
var _pyfunc_int = function (x, base) { // nargs: 1 2
    if(base !== undefined) return parseInt(x, base);
    return x<0 ? Math.ceil(x): Math.floor(x);
};
var _pyfunc_op_add = function (a, b) { // nargs: 2
    if (Array.isArray(a) && Array.isArray(b)) {
        return a.concat(b);
    } return a + b;
};
var _pyfunc_op_contains = function op_contains (a, b) { // nargs: 2
    if (b == null) {
    } else if (Array.isArray(b)) {
        for (var i=0; i<b.length; i++) {if (_pyfunc_op_equals(a, b[i]))
                                           return true;}
        return false;
    } else if (b.constructor === Object) {
        for (var k in b) {if (a == k) return true;}
        return false;
    } else if (b.constructor == String) {
        return b.indexOf(a) >= 0;
    } var e = Error('Not a container: ' + b); e.name='TypeError'; throw e;
};
var _pyfunc_op_equals = function op_equals (a, b) { // nargs: 2
    var a_type = typeof a;
    // If a (or b actually) is of type string, number or boolean, we don't need
    // to do all the other type checking below.
    if (a_type === "string" || a_type === "boolean" || a_type === "number") {
        return a == b;
    }

    if (a == null || b == null) {
    } else if (Array.isArray(a) && Array.isArray(b)) {
        var i = 0, iseq = a.length == b.length;
        while (iseq && i < a.length) {iseq = op_equals(a[i], b[i]); i+=1;}
        return iseq;
    } else if (a.constructor === Object && b.constructor === Object) {
        var akeys = Object.keys(a), bkeys = Object.keys(b);
        akeys.sort(); bkeys.sort();
        var i=0, k, iseq = op_equals(akeys, bkeys);
        while (iseq && i < akeys.length)
            {k=akeys[i]; iseq = op_equals(a[k], b[k]); i+=1;}
        return iseq;
    } return a == b;
};
var _pyfunc_op_error = function (etype, msg) { // nargs: 2
    var e = new Error(etype + ': ' + msg);
    e.name = etype
    return e;
};
var _pyfunc_op_mult = function (a, b) { // nargs: 2
    if ((typeof a === 'number') + (typeof b === 'number') === 1) {
        if (a.constructor === String) return _pymeth_repeat.call(a, b);
        if (b.constructor === String) return _pymeth_repeat.call(b, a);
        if (Array.isArray(b)) {var t=a; a=b; b=t;}
        if (Array.isArray(a)) {
            var res = []; for (var i=0; i<b; i++) res = res.concat(a);
            return res;
        }
    } return a * b;
};
var _pyfunc_str = String;
var _pyfunc_truthy = function (v) {
    if (v === null || typeof v !== "object") {return v;}
    else if (v.length !== undefined) {return v.length ? v : false;}
    else if (v.byteLength !== undefined) {return v.byteLength ? v : false;}
    else if (v.constructor !== Object) {return true;}
    else {return Object.getOwnPropertyNames(v).length ? v : false;}
};
var _pymeth_append = function (x) { // nargs: 1
    if (!Array.isArray(this)) return this.append.apply(this, arguments);
    this.push(x);
};
var _pymeth_count = function (x, start, stop) { // nargs: 1 2 3
    start = (start === undefined) ? 0 : start;
    stop = (stop === undefined) ? this.length : stop;
    start = Math.max(0, ((start < 0) ? this.length + start : start));
    stop = Math.min(this.length, ((stop < 0) ? this.length + stop : stop));
    if (Array.isArray(this)) {
        var count = 0;
        for (var i=0; i<this.length; i++) {
            if (_pyfunc_op_equals(this[i], x)) {count+=1;}
        } return count;
    } else if (this.constructor == String) {
        var count = 0, i = start;
        while (i >= 0 && i < stop) {
            i = this.indexOf(x, i);
            if (i < 0) break;
            count += 1;
            i += Math.max(1, x.length);
        } return count;
    } else return this.count.apply(this, arguments);
};
var _pymeth_extend = function (x) { // nargs: 1
    if (!Array.isArray(this)) return this.extend.apply(this, arguments);
    this.push.apply(this, x);
};
var _pymeth_find = function (x, start, stop) { // nargs: 1 2 3
    if (this.constructor !== String) return this.find.apply(this, arguments);
    start = (start === undefined) ? 0 : start;
    stop = (stop === undefined) ? this.length : stop;
    start = Math.max(0, ((start < 0) ? this.length + start : start));
    stop = Math.min(this.length, ((stop < 0) ? this.length + stop : stop));
    var i = this.slice(start, stop).indexOf(x);
    if (i >= 0) return i + start;
    return -1;
};
var _pymeth_get = function (key, d) { // nargs: 1 2
    if (this.constructor !== Object) return this.get.apply(this, arguments);
    if (this[key] !== undefined) {return this[key];}
    else if (d !== undefined) {return d;}
    else {return null;}
};
var _pymeth_index = function (x, start, stop) { // nargs: 1 2 3
    start = (start === undefined) ? 0 : start;
    stop = (stop === undefined) ? this.length : stop;
    start = Math.max(0, ((start < 0) ? this.length + start : start));
    stop = Math.min(this.length, ((stop < 0) ? this.length + stop : stop));
    if (Array.isArray(this)) {
        for (var i=start; i<stop; i++) {
            if (_pyfunc_op_equals(this[i], x)) {return i;} // indexOf cant
        }
    } else if (this.constructor === String) {
        var i = this.slice(start, stop).indexOf(x);
        if (i >= 0) return i + start;
    } else return this.index.apply(this, arguments);
    var e = Error(x); e.name='ValueError'; throw e;
};
var _pymeth_join = function (x) { // nargs: 1
    if (this.constructor !== String) return this.join.apply(this, arguments);
    return x.join(this);  // call join on the list instead of the string.
};
var _pymeth_lower = function () { // nargs: 0
    if (this.constructor !== String) return this.lower.apply(this, arguments);
    return this.toLowerCase();
};
var _pymeth_lstrip = function (chars) { // nargs: 0 1
    if (this.constructor !== String) return this.lstrip.apply(this, arguments);
    chars = (chars === undefined) ? ' \t\r\n' : chars;
    for (var i=0; i<this.length; i++) {
        if (chars.indexOf(this[i]) < 0) return this.slice(i);
    } return '';
};
var _pymeth_repeat = function(count) { // nargs: 0
    if (this.repeat) return this.repeat(count);
    if (count < 1) return '';
    var result = '', pattern = this.valueOf();
    while (count > 1) {
        if (count & 1) result += pattern;
        count >>= 1, pattern += pattern;
    }
    return result + pattern;
};
var _pymeth_replace = function (s1, s2, count) {  // nargs: 2 3
    if (this.constructor !== String) return this.replace.apply(this, arguments);
    var i = 0, i2, parts = [];
    count = (count === undefined) ? 1e20 : count;
    while (count > 0) {
        i2 = this.indexOf(s1, i);
        if (i2 >= 0) {
            parts.push(this.slice(i, i2));
            parts.push(s2);
            i = i2 + s1.length;
            count -= 1;
        } else break;
    }
    parts.push(this.slice(i));
    return parts.join('');
};
var _pymeth_rstrip = function (chars) { // nargs: 0 1
    if (this.constructor !== String) return this.rstrip.apply(this, arguments);
    chars = (chars === undefined) ? ' \t\r\n' : chars;
    for (var i=this.length-1; i>=0; i--) {
        if (chars.indexOf(this[i]) < 0) return this.slice(0, i+1);
    } return '';
};
var _pymeth_split = function (sep, count) { // nargs: 0, 1 2
    if (this.constructor !== String) return this.split.apply(this, arguments);
    if (sep === '') {var e = Error('empty sep'); e.name='ValueError'; throw e;}
    sep = (sep === undefined) ? /\s/ : sep;
    if (count === undefined) { return this.split(sep); }
    var res = [], i = 0, index1 = 0, index2 = 0;
    while (i < count && index1 < this.length) {
        index2 = this.indexOf(sep, index1);
        if (index2 < 0) { break; }
        res.push(this.slice(index1, index2));
        index1 = index2 + sep.length || 1;
        i += 1;
    }
    res.push(this.slice(index1));
    return res;
};
var _pymeth_strip = function (chars) { // nargs: 0 1
    if (this.constructor !== String) return this.strip.apply(this, arguments);
    chars = (chars === undefined) ? ' \t\r\n' : chars;
    var i, s1 = this, s2 = '', s3 = '';
    for (i=0; i<s1.length; i++) {
        if (chars.indexOf(s1[i]) < 0) {s2 = s1.slice(i); break;}
    } for (i=s2.length-1; i>=0; i--) {
        if (chars.indexOf(s2[i]) < 0) {s3 = s2.slice(0, i+1); break;}
    } return s3;
};
var _pymeth_upper = function () { // nargs: 0
    if (this.constructor !== String) return this.upper.apply(this, arguments);
    return this.toUpperCase();
};
var anchor, art_ink, as_pdf, as_svg, background_level, connector, coordtext, crossing_point, ellipse_path, esc, flow_advice, getsize, group_svg, ink, inspect_connections, inspector_read, inspector_value, label_line, label_parts, layout_review, merged, mix, num, operator_inputs, pdf_color, pdf_font, pdf_image, pdf_path, pdfadd, pdfref, pdfstream, port_review, position, put, quad, reading_box, reading_review, render_model, rich_tokens, segment_hits_label, shapes, vector_parts, vector_piece, witness_fill;
num = function flx_num (x) {
    var a, s;
    a = _pyfunc_int(((_pyfunc_op_mult(_pyfunc_abs(x), 10000)) + 0.50000002));
    s = _pyfunc_str(Math.floor(a/10000));
    if (_pyfunc_truthy(a % 10000)) {
        s = _pyfunc_op_add(s, "." + (_pymeth_rstrip.call(((_pyfunc_str((10000 + (a % 10000))).slice(1))), "0")));
    }
    if (((x < 0) && (a > 0))) {
        return "-" + s;
    }
    return s;
};

esc = function flx_esc (s) {
    return _pymeth_replace.call(((_pymeth_replace.call(((_pymeth_replace.call(((_pymeth_replace.call(_pyfunc_str(s), "&", "&amp;"))), "<", "&lt;"))), ">", "&gt;"))), ("\""), "&quot;");
};

ink = function flx_ink (book, c) {
    var ch, err_2, err_3, stub1_seq, stub2_itr, value;
    if ((!_pyfunc_truthy(c))) {
        return "";
    }
    value = _pymeth_get.call(book["colors"], c, c);
    if ((_pyfunc_truthy(value.length != 7) || (!_pyfunc_op_equals(value[0], "#")))) {
        throw _pyfunc_op_error('ValueError', ("Use a color role or #RRGGBB: " + value));
    }
    stub1_seq = _pymeth_upper.call(value.slice(1));
    if ((typeof stub1_seq === "object") && (!Array.isArray(stub1_seq))) { stub1_seq = Object.keys(stub1_seq);}
    for (stub2_itr = 0; stub2_itr < stub1_seq.length; stub2_itr += 1) {
        ch = stub1_seq[stub2_itr];
        if ((!_pyfunc_op_contains(ch, "0123456789ABCDEF"))) {
            throw _pyfunc_op_error('ValueError', ("Invalid hex color: " + value));
        }
    }
    return value;
};

getsize = function flx_getsize (book, value) {
    var err_3;
    if ((Object.prototype.toString.call(value).slice(8,-1).toLowerCase() === 'string')) {
        if ((((!_pyfunc_op_equals(value, "body"))) && ((!_pyfunc_op_contains(value, book["sizes"]))))) {
            throw _pyfunc_op_error('ValueError', ("Unknown size role: " + value));
        }
        return _pymeth_get.call(book["sizes"], value, 9);
    }
    return value;
};

merged = function flx_merged (a, b) {
    if ((!_pyfunc_truthy(a))) {
        return [b[0], b[1], b[2], b[3]];
    }
    return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])];
};

position = function flx_position (key, axis, specs, memo, trail) {
    var d, delta, err_2, parent, tag, target, val;
    tag = (key + ".") + axis;
    if (_pyfunc_op_contains(tag, memo)) {
        return memo[tag];
    }
    if (_pyfunc_truthy(_pyfunc_op_contains(key, trail) || (!_pyfunc_op_contains(key, specs)))) {
        throw _pyfunc_op_error('ValueError', ("Check reference or anchor cycle: " + key));
    }
    d = specs[key];
    parent = _pymeth_get.call(d, "parent", "");
    delta = _pymeth_get.call(d, axis, 0);
    if ((_pyfunc_op_contains(axis, (_pymeth_get.call(d, "align_to", ({})))))) {
        target = d["align_to"][axis];
        parent = target[0];
        delta = target[1];
    }
    val = delta;
    if (_pyfunc_truthy(parent)) {
        val = _pyfunc_op_add(val, position(parent, axis, specs, memo, _pyfunc_op_add(trail, [key])));
    }
    memo[tag] = val;
    return val;
};

rich_tokens = function flx_rich_tokens (text, italic) {
    var alpha, c, i, j, part, skip, start, stub3_seq, stub4_itr, tag, tokens;
    tokens = [];
    start = 0;
    i = 0;
    while (i < text.length) {
        tag = "run";
        j = -1;
        skip = 1;
        if (_pyfunc_op_equals(text[i], "*")) {
            j = _pymeth_find.call(text, "*", (i + 1));
        } else if ((_pyfunc_op_contains(text[i], "_^") && ((_pyfunc_op_contains(text.slice(i,i + 2), ["_{", "^{"]))))) {
            j = _pymeth_find.call(text, "}", (i + 2));
            skip = 2;
            tag = (_pyfunc_op_equals(text[i], "_"))? ("sub") : ("sup");
        }
        if ((j > _pyfunc_op_add(i, skip))) {
            if ((i > start)) {
                _pymeth_append.call(tokens, ["run", text.slice(start,i), italic]);
            }
            part = text.slice(_pyfunc_op_add(i, skip),j);
            alpha = true;
            stub3_seq = part;
            if ((typeof stub3_seq === "object") && (!Array.isArray(stub3_seq))) { stub3_seq = Object.keys(stub3_seq);}
            for (stub4_itr = 0; stub4_itr < stub3_seq.length; stub4_itr += 1) {
                c = stub3_seq[stub4_itr];
                if ((_pyfunc_op_equals(_pymeth_upper.call(c), _pymeth_lower.call(c)))) {
                    alpha = false;
                }
            }
            _pymeth_append.call(tokens, [tag, part, _pyfunc_op_equals(tag, "run") || _pyfunc_truthy(alpha) || italic]);
            i = j + 1;
            start = i;
        } else {
            i += 1;
        }
    }
    if ((start < text.length)) {
        _pymeth_append.call(tokens, ["run", text.slice(start), italic]);
    }
    return tokens;
};

put = function flx_put (g, key, p) {
    p["part"] = key;
    _pymeth_append.call(g["parts"], p);
    g["box"] = merged(g["box"], p["box"]);
    g["partbox"][key] = merged(_pymeth_get.call(g["partbox"], key, []), p["box"]);
    return null;
};

label_parts = function flx_label_parts (doc, fonts, g, d, notices) {
    var i, label, lines, seq, size, step, y;
    size = getsize(doc, _pymeth_get.call(d, "size", "body"));
    seq = ({run: 0, sub: 0, sup: 0});
    label = _pymeth_get.call(d, "text", "");
    if (_pyfunc_truthy((_pyfunc_truthy(_pymeth_get.call(d, "wrapBefore", ""))) && _pyfunc_op_contains(d["wrapBefore"], label) && ((!_pyfunc_op_contains("\n", label))))) {
        i = _pymeth_find.call(label, d["wrapBefore"]);
        if ((i > 0)) {
            label = ((_pymeth_rstrip.call(label.slice(0,i))) + "\n") + label.slice(i);
        }
    }
    lines = _pymeth_split.call(label, "\n");
    step = _pyfunc_op_mult(size, _pymeth_get.call(d, "leading", 1.22));
    for (i = 0; i < lines.length; i += 1) {
        y = _pyfunc_op_add(g["y"], (_pyfunc_op_mult((i - ((lines.length - 1) / 2)), step)));
        label_line(doc, fonts, g, d, notices, seq, lines[i], size, y);
    }
    if ((!_pyfunc_truthy(g["parts"]))) {
        _pymeth_append.call(notices, ([d["id"], "empty", ""]));
        g["box"] = [g["x"] - 2, g["y"] - 4, g["x"] + 2, g["y"] + 4];
    }
    return null;
};

label_line = function flx_label_line (doc, fonts, g, d, notices, seq, value, size, baseline) {
    var advance, after, align, base, bold, c, col, f, ff, font, high, italic, leftpad, line, low, old_width, over, p, pair_start, part, pieces, previous, role, run, scale, second, shift, slot, space, string, stub10_itr, stub5_seq, stub6_itr, stub7_seq, stub8_itr, stub9_seq, text, ti, token, tokens, trimmed, width, z;
    pieces = [];
    width = 0;
    tokens = rich_tokens(value, _pymeth_get.call(d, "italic", false));
    pair_start = 0;
    previous = false;
    for (ti = 0; ti < tokens.length; ti += 1) {
        token = tokens[ti];
        role = token[0];
        second = previous;
        previous = false;
        old_width = width;
        if (_pyfunc_truthy(second)) {
            width = pair_start;
        } else if (((_pyfunc_truthy(_pymeth_get.call(d, "stack_scripts", false))) && ((!_pyfunc_op_equals(role, "run"))) && (((ti + 1) < tokens.length)))) {
            after = tokens[ti + 1][0];
            if ((((!_pyfunc_op_equals(after, "run"))) && ((!_pyfunc_op_equals(after, role))))) {
                pair_start = width;
                previous = true;
            }
        }
        seq[role] += 1;
        part = _pyfunc_op_add(role, _pyfunc_str(seq[role]));
        over = _pymeth_get.call(((_pymeth_get.call(d, "parts", ({})))), part, ({}));
        scale = (_pyfunc_op_equals(role, "run"))? (1) : (_pymeth_get.call(d, "script_scale", 0.78));
        z = getsize(doc, _pymeth_get.call(over, "size", _pyfunc_op_mult(size, scale)));
        bold = _pymeth_get.call(over, "bold", _pymeth_get.call(d, "bold", false));
        italic = _pymeth_get.call(over, "italic", token[2]);
        slot = _pyfunc_op_add(((_pyfunc_truthy(bold))? (1) : (0)), ((_pyfunc_truthy(italic))? (2) : (0)));
        font = _pyfunc_op_add((_pymeth_get.call(over, "font", _pymeth_get.call(d, "font", doc["font"]))), _pyfunc_str(slot));
        col = ink(doc, _pymeth_get.call(over, "color", _pymeth_get.call(d, "color", "#000000")));
        shift = 0;
        if (_pyfunc_op_equals(role, "sub")) {
            shift = _pyfunc_op_mult(0.22, size);
        }
        if (_pyfunc_op_equals(role, "sup")) {
            shift = _pyfunc_op_mult((-0.32), size);
        }
        if (_pyfunc_truthy(_pyfunc_truthy(second) || previous)) {
            shift = (_pyfunc_op_equals(role, "sub"))? (_pyfunc_op_mult(0.32, size)) : (_pyfunc_op_mult((-0.4), size));
        }
        text = _pymeth_get.call(over, "text", token[1]);
        line = [];
        stub5_seq = text;
        if ((typeof stub5_seq === "object") && (!Array.isArray(stub5_seq))) { stub5_seq = Object.keys(stub5_seq);}
        for (stub6_itr = 0; stub6_itr < stub5_seq.length; stub6_itr += 1) {
            c = stub5_seq[stub6_itr];
            ff = font;
            if ((!_pyfunc_op_contains(c, (fonts[ff]["widths"])))) {
                if ((_pyfunc_op_contains("cn", fonts) && ((_pyfunc_op_contains(c, (fonts["cn"]["widths"])))))) {
                    ff = "cn";
                } else if ((_pyfunc_op_contains(c, (fonts["f00"]["widths"])))) {
                    ff = "f00";
                } else {
                    _pymeth_append.call(notices, ([d["id"], "glyph", c]));
                    c = "?";
                }
            }
            advance = (_pyfunc_op_mult((fonts[ff]["widths"][c][0]), z)) / 1000;
            if ((((!_pyfunc_truthy(line))) || (!_pyfunc_op_equals((line[line.length -1][0]), ff)))) {
                _pymeth_append.call(line, [ff, "", 0]);
            }
            line[line.length -1][1] = _pyfunc_op_add(line[line.length -1][1], c);
            line[line.length -1][2] = _pyfunc_op_add(line[line.length -1][2], advance);
        }
        stub7_seq = line;
        if ((typeof stub7_seq === "object") && (!Array.isArray(stub7_seq))) { stub7_seq = Object.keys(stub7_seq);}
        for (stub8_itr = 0; stub8_itr < stub7_seq.length; stub8_itr += 1) {
            run = stub7_seq[stub8_itr];
            ff = run[0];
            string = run[1];
            space = (_pyfunc_op_mult((fonts[ff]["widths"][" "][0]), z)) / 1000;
            trimmed = _pymeth_strip.call(string, " ");
            leftpad = string.length - (_pymeth_lstrip.call(string, " ").length);
            if (_pyfunc_truthy(trimmed)) {
                _pymeth_append.call(pieces, (({part: part, kind: "text", face: ff, text: trimmed, color: col, bold: _pyfunc_truthy(bold) && ((!_pyfunc_op_equals(ff, "cn"))), italic: _pyfunc_truthy(italic) && ((!_pyfunc_op_equals(ff, "cn"))), size: z, x: _pyfunc_op_add((_pyfunc_op_add(width, _pyfunc_op_mult(leftpad, space))), _pymeth_get.call(over, "dx", 0)), y: _pyfunc_op_add(_pyfunc_op_add(baseline, shift), _pymeth_get.call(over, "dy", 0)), w: run[2] - (_pyfunc_op_mult((string.length - trimmed.length), space))})));
            }
            width = _pyfunc_op_add(width, run[2]);
        }
        if (_pyfunc_truthy(second)) {
            width = Math.max(width, old_width);
        }
    }
    align = _pymeth_get.call(d, "align", "middle");
    base = g["x"] - ((_pyfunc_op_equals(align, "start"))? (0) : ((_pyfunc_op_equals(align, "end"))? (width) : (width / 2)));
    if ((((_pymeth_get.call(d, "max_w", 0) > 0)) && ((width > (d["max_w"] + 0.05))))) {
        _pymeth_append.call(notices, ([d["id"], "long", num(width)]));
    }
    stub9_seq = pieces;
    if ((typeof stub9_seq === "object") && (!Array.isArray(stub9_seq))) { stub9_seq = Object.keys(stub9_seq);}
    for (stub10_itr = 0; stub10_itr < stub9_seq.length; stub10_itr += 1) {
        p = stub9_seq[stub10_itr];
        f = fonts[p["face"]];
        p["x"] = _pyfunc_op_add(p["x"], base);
        high = _pyfunc_op_mult(f["ascent"], p["size"]) / 1000;
        low = _pyfunc_op_mult(f["descent"], p["size"]) / 1000;
        p["base"] = _pyfunc_op_add(p["y"], (_pyfunc_op_add(high, low) / 2));
        p["box"] = [p["x"], p["base"] - high, _pyfunc_op_add(p["x"], p["w"]), p["base"] - low];
        put(g, p["part"], p);
    }
    return null;
};

quad = function flx_quad (doc, g, d, name, kind, l, t, w, h, fill, stroke, lw) {
    var a, b, border, color, left, ov, p, pen, right, v, x, y;
    ov = _pymeth_get.call(((_pymeth_get.call(d, "parts", ({})))), name, ({}));
    x = _pyfunc_op_add(l, _pymeth_get.call(ov, "dx", 0));
    y = _pyfunc_op_add(t, _pymeth_get.call(ov, "dy", 0));
    a = _pymeth_get.call(ov, "w", w);
    b = _pymeth_get.call(ov, "h", h);
    pen = _pymeth_get.call(ov, "lw", lw);
    color = ink(doc, _pymeth_get.call(ov, "stroke", stroke));
    border = (_pyfunc_truthy(color))? (pen / 2) : (0);
    p = ({kind: kind, x: x, y: y, w: a, h: b, fill: ink(doc, _pymeth_get.call(ov, "fill", fill)), stroke: color, lw: pen, box: [x - border, y - border, _pyfunc_op_add(_pyfunc_op_add(x, a), border), _pyfunc_op_add(_pyfunc_op_add(y, b), border)]});
    if (_pyfunc_op_equals(kind, "encoder")) {
        v = _pyfunc_op_mult(_pymeth_get.call(d, "taper", 0.16), b);
        left = (_pyfunc_truthy(_pymeth_get.call(d, "flip", false)))? (0) : (v);
        right = v - left;
        p["kind"] = "path";
        p["pts"] = [[x, _pyfunc_op_add(y, left)], [_pyfunc_op_add(x, a), _pyfunc_op_add(y, right)], [_pyfunc_op_add(x, a), _pyfunc_op_add(y, b) - right], [x, _pyfunc_op_add(y, b) - left]];
    }
    put(g, name, p);
    return null;
};

mix = function flx_mix (c, tone) {
    var amount, digits, full, i, old, result, stub11_seq, stub12_itr, v;
    if ((((!_pyfunc_truthy(c))) || _pyfunc_op_equals(tone, 0))) {
        return c;
    }
    digits = "0123456789ABCDEF";
    full = _pymeth_upper.call(c);
    result = "#";
    amount = Math.min(1, _pyfunc_abs(tone));
    stub11_seq = [1, 3, 5];
    if ((typeof stub11_seq === "object") && (!Array.isArray(stub11_seq))) { stub11_seq = Object.keys(stub11_seq);}
    for (stub12_itr = 0; stub12_itr < stub11_seq.length; stub12_itr += 1) {
        i = stub11_seq[stub12_itr];
        old = _pyfunc_op_add((_pyfunc_op_mult(_pymeth_index.call(digits, full[i]), 16)), _pymeth_index.call(digits, full[i + 1]));
        v = _pyfunc_int(((_pyfunc_op_add((_pyfunc_op_mult(old, (1 - amount))), (_pyfunc_op_mult((((tone > 0))? (255) : (0)), amount)))) + 0.5000001));
        result = _pyfunc_op_add(result, _pyfunc_op_add(digits[Math.floor(v/16)], digits[v % 16]));
    }
    return result;
};

art_ink = function flx_art_ink (doc, d, ref) {
    if (_pyfunc_op_equals(ref, "@fill")) {
        return ink(doc, _pymeth_get.call(d, "fill", "#507C99"));
    }
    if (_pyfunc_op_equals(ref, "@accent")) {
        return ink(doc, _pymeth_get.call(d, "highlight", "#E58B5B"));
    }
    if (_pyfunc_op_equals(ref, "@stroke")) {
        return ink(doc, _pymeth_get.call(d, "stroke", ""));
    }
    return ink(doc, ref);
};

vector_parts = function flx_vector_parts (doc, g, d) {
    var a, b, border, ch, err_2, err_3, err_4, fill, h, key, kind, lw, m, ov, p, pen, pts, seen, shapes, stub13_seq, stub14_itr, stub15_seq, stub16_itr, stub17_seq, stub18_itr, sx, sy, u, units, v, w, x, xy, y;
    w = d["w"];
    h = d["h"];
    units = _pymeth_get.call(d, "view", [w, h]);
    if ((Math.min(units[0], units[1]) <= 0)) {
        throw _pyfunc_op_error('ValueError', "Invalid vector view");
    }
    sx = w / units[0];
    sy = h / units[1];
    shapes = d["marks"];
    if (((shapes.length < 1) || (shapes.length > 8000))) {
        throw _pyfunc_op_error('ValueError', "Expected 1 to 8000 vector marks");
    }
    seen = ({});
    stub17_seq = shapes;
    if ((typeof stub17_seq === "object") && (!Array.isArray(stub17_seq))) { stub17_seq = Object.keys(stub17_seq);}
    for (stub18_itr = 0; stub18_itr < stub17_seq.length; stub18_itr += 1) {
        m = stub17_seq[stub18_itr];
        key = m["id"];
        if (_pyfunc_truthy(((!_pyfunc_truthy(key))) || _pyfunc_op_contains(key, seen) || _pyfunc_op_contains("--", key) || _pyfunc_op_contains(".", key) || _pyfunc_op_contains(key, ["frame", "shadow", "constructor", "hasOwnProperty", "prototype", "__proto__", "toString"]))) {
            throw _pyfunc_op_error('ValueError', "Invalid or reused mark ID");
        }
        stub13_seq = key;
        if ((typeof stub13_seq === "object") && (!Array.isArray(stub13_seq))) { stub13_seq = Object.keys(stub13_seq);}
        for (stub14_itr = 0; stub14_itr < stub13_seq.length; stub14_itr += 1) {
            ch = stub13_seq[stub14_itr];
            if ((!_pyfunc_op_contains(ch, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"))) {
                throw _pyfunc_op_error('ValueError', "Use ASCII mark IDs");
            }
        }
        seen[key] = true;
        ov = _pymeth_get.call(((_pymeth_get.call(d, "parts", ({})))), key, ({}));
        x = _pyfunc_op_add((g["x"] - (w / 2)), _pymeth_get.call(ov, "dx", 0));
        y = _pyfunc_op_add((g["y"] - (h / 2)), _pymeth_get.call(ov, "dy", 0));
        kind = _pymeth_get.call(m, "kind", "path");
        if ((!_pyfunc_op_contains(kind, ["rect", "dot", "path"]))) {
            throw _pyfunc_op_error('ValueError', "Vector marks require rect, dot or path");
        }
        fill = mix(art_ink(doc, d, _pymeth_get.call(m, "fill", "@fill")), _pymeth_get.call(m, "tone", 0));
        if (_pyfunc_op_contains("fill", ov)) {
            fill = ink(doc, ov["fill"]);
        }
        pen = art_ink(doc, d, _pymeth_get.call(ov, "stroke", _pymeth_get.call(m, "stroke", "")));
        if (_pyfunc_truthy((_pyfunc_truthy(_pymeth_get.call(m, "seal", false))) && ((!_pyfunc_truthy(pen))) && ((!_pyfunc_op_contains("stroke", ov))))) {
            pen = fill;
        }
        lw = _pymeth_get.call(ov, "lw", (_pyfunc_op_mult((_pymeth_get.call(m, "lw", _pymeth_get.call(d, "lw", 0.5))), Math.min(sx, sy))));
        border = (_pyfunc_truthy(pen))? (lw / 2) : (0);
        p = ({kind: kind, fill: fill, stroke: pen, lw: lw, dash: _pymeth_get.call(m, "dash", false)});
        if (_pyfunc_op_equals(kind, "path")) {
            pts = [];
            b = [];
            if (((m["points"].length) < 2)) {
                throw _pyfunc_op_error('ValueError', "Vector path requires at least two vertices");
            }
            stub15_seq = m["points"];
            if ((typeof stub15_seq === "object") && (!Array.isArray(stub15_seq))) { stub15_seq = Object.keys(stub15_seq);}
            for (stub16_itr = 0; stub16_itr < stub15_seq.length; stub16_itr += 1) {
                xy = stub15_seq[stub16_itr];
                u = _pyfunc_op_add(x, _pyfunc_op_mult(sx, xy[0]));
                v = _pyfunc_op_add(y, _pyfunc_op_mult(sy, xy[1]));
                _pymeth_append.call(pts, [u, v]);
                b = merged(b, [u - border, v - border, _pyfunc_op_add(u, border), _pyfunc_op_add(v, border)]);
            }
            p["pts"] = pts;
            p["box"] = b;
        } else {
            a = _pyfunc_op_mult(m["w"], sx);
            b = _pyfunc_op_mult(m["h"], sy);
            if ((Math.min(a, b) <= 0)) {
                throw _pyfunc_op_error('ValueError', "Vector dot and rectangle sizes must be positive");
            }
            u = (_pyfunc_op_add(x, _pyfunc_op_mult(m["x"], sx))) - (a / 2);
            v = (_pyfunc_op_add(y, _pyfunc_op_mult(m["y"], sy))) - (b / 2);
            p["x"] = u;
            p["y"] = v;
            p["w"] = a;
            p["h"] = b;
            p["box"] = [u - border, v - border, _pyfunc_op_add(_pyfunc_op_add(u, a), border), _pyfunc_op_add(_pyfunc_op_add(v, b), border)];
        }
        put(g, key, p);
    }
    return null;
};

shapes = function flx_shapes (doc, g, d, notices) {
    var c, ch, cols, cw, fill, gap, h, i, j, kind, l, lw, part, rows, selected, shift, step, stroke, t, w;
    kind = d["kind"];
    w = d["w"];
    h = d["h"];
    l = g["x"] - (w / 2);
    t = g["y"] - (h / 2);
    if (_pyfunc_op_equals(kind, "image")) {
        put(g, "pixels", ({kind: "image", x: l, y: t, w: w, h: h, file: d["file"], box: [l, t, _pyfunc_op_add(l, w), _pyfunc_op_add(t, h)]}));
        return null;
    }
    fill = _pymeth_get.call(d, "fill", "#ffffff");
    stroke = _pymeth_get.call(d, "stroke", "");
    lw = _pymeth_get.call(d, "lw", 0.5);
    if (_pyfunc_truthy(_pymeth_get.call(d, "shadow", ""))) {
        shift = _pymeth_get.call(d, "lift", [1.4, 1.6]);
        quad(doc, g, d, "shadow", (_pyfunc_op_equals(kind, "grid"))? ("rect") : (kind), _pyfunc_op_add(l, shift[0]), _pyfunc_op_add(t, shift[1]), w, h, d["shadow"], "", lw);
    }
    if ((!_pyfunc_op_equals(kind, "grid"))) {
        quad(doc, g, d, "body", kind, l, t, w, h, fill, stroke, lw);
        return null;
    }
    rows = _pymeth_get.call(d, "rows", 4);
    cols = _pymeth_get.call(d, "cols", 4);
    gap = _pymeth_get.call(d, "gap", 0.55);
    for (i = _pymeth_get.call(d, "layers", 1) - 1; i > 0; i += -1) {
        step = _pyfunc_op_mult(_pymeth_get.call(d, "step", 1.7), i);
        quad(doc, g, d, "back" + _pyfunc_str(i), "rect", _pyfunc_op_add(l, step), t - step, w, h, _pymeth_get.call(d, "back", fill), stroke, lw);
    }
    if (((Math.min((w / cols), (h / rows))) <= gap)) {
        gap = _pyfunc_op_mult((Math.min((w / cols), (h / rows))), 0.2);
        _pymeth_append.call(notices, ([d["id"], "small", ""]));
    }
    cw = (w - (_pyfunc_op_mult((cols - 1), gap))) / cols;
    ch = (h - (_pyfunc_op_mult((rows - 1), gap))) / rows;
    selected = _pymeth_get.call(d, "selected", []);
    for (i = 0; i < rows; i += 1) {
        for (j = 0; j < cols; j += 1) {
            part = (("r" + (_pyfunc_str((i + 1)))) + "c") + (_pyfunc_str((j + 1)));
            c = ((_pyfunc_op_contains((i + 1), selected)))? (_pymeth_get.call(d, "highlight", fill)) : (fill);
            c = _pymeth_get.call(((_pymeth_get.call(d, "cells", ({})))), part, c);
            quad(doc, g, d, part, "rect", _pyfunc_op_add(l, (_pyfunc_op_mult(j, _pyfunc_op_add(cw, gap)))), _pyfunc_op_add(t, (_pyfunc_op_mult(i, _pyfunc_op_add(ch, gap)))), cw, ch, c, "", 0.5);
        }
    }
    if (_pyfunc_truthy(stroke)) {
        quad(doc, g, d, "frame", "rect", l, t, w, h, "", stroke, lw);
    }
    return null;
};

anchor = function flx_anchor (model, groups, expr, gap, delta, notices, linkid) {
    var b, d, err_2, g, halves, key, names, side, sub, x, y;
    halves = _pymeth_split.call(expr, ".");
    if (_pyfunc_truthy(_pyfunc_truthy(halves.length != 2) || (!_pyfunc_op_contains(halves[1], ["c", "n", "s", "w", "e", "nw", "ne", "sw", "se"])))) {
        throw _pyfunc_op_error('ValueError', ("Invalid port: " + expr));
    }
    names = _pymeth_split.call(halves[0], "--");
    key = names[0];
    if ((!_pyfunc_op_contains(key, groups))) {
        throw _pyfunc_op_error('ValueError', ("Missing endpoint: " + expr));
    }
    d = model[key];
    g = groups[key];
    b = g["box"];
    if ((names.length > 1)) {
        sub = names[1];
        if (_pyfunc_op_contains(sub, g["partbox"])) {
            b = g["partbox"][sub];
        } else {
            _pymeth_append.call(notices, [linkid, "anchor", expr]);
        }
    } else if ((_pyfunc_op_contains("w", d) && _pyfunc_op_contains("h", d))) {
        b = [g["x"] - (d["w"] / 2), g["y"] - (d["h"] / 2), _pyfunc_op_add(g["x"], (d["w"] / 2)), _pyfunc_op_add(g["y"], (d["h"] / 2))];
    }
    side = halves[1];
    x = _pyfunc_op_add(b[0], b[2]) / 2;
    y = _pyfunc_op_add(b[1], b[3]) / 2;
    if (_pyfunc_op_contains("w", side)) {
        x = b[0] - gap;
    }
    if (_pyfunc_op_contains("e", side)) {
        x = _pyfunc_op_add(b[2], gap);
    }
    if (_pyfunc_op_contains("n", side)) {
        y = b[1] - gap;
    }
    if (_pyfunc_op_contains("s", side)) {
        y = _pyfunc_op_add(b[3], gap);
    }
    return [_pyfunc_op_add(x, delta[0]), _pyfunc_op_add(y, delta[1])];
};

connector = function flx_connector (doc, g, d, specs, groups, notices) {
    var a, arrow, b, box, coords, delta, dx, dy, ends, err_3, k, length, link, lw, p, pads, point, pts, q, route, scale, stub19_seq, stub20_itr, stub21_seq, stub22_itr, stub23_seq, stub24_itr, stub25_seq, stub26_itr, tip, u, v, x, y;
    link = _pyfunc_op_equals(d["kind"], "link");
    pts = [];
    if (_pyfunc_truthy(link)) {
        pads = _pymeth_get.call(d, "gap", 1.2);
        if ((!Array.isArray(pads))) {
            pads = [pads, pads];
        }
        ends = [];
        stub19_seq = ["a", "b"];
        if ((typeof stub19_seq === "object") && (!Array.isArray(stub19_seq))) { stub19_seq = Object.keys(stub19_seq);}
        for (stub20_itr = 0; stub20_itr < stub19_seq.length; stub20_itr += 1) {
            k = stub19_seq[stub20_itr];
            delta = _pymeth_get.call(d, (k + "_offset"), [0, 0]);
            _pymeth_append.call(ends, anchor(specs, groups, d[k], pads[ends.length], delta, notices, d["id"]));
        }
        p = ends[0];
        q = ends[1];
        _pymeth_append.call(pts, p);
        route = _pymeth_get.call(d, "route", "direct");
        u = p[0];
        v = p[1];
        x = q[0];
        y = q[1];
        if ((!_pyfunc_op_contains(route, ["direct", "x", "y", "hv", "vh"]))) {
            throw _pyfunc_op_error('ValueError', ("Invalid link route: " + route));
        }
        if (_pyfunc_op_equals(route, "direct")) {
            _pymeth_extend.call(pts, _pymeth_get.call(d, "via", []));
        }
        if (((((_pyfunc_abs((u - x))) > (1e-05))) && (((_pyfunc_abs((y - v))) > (1e-05))))) {
            if (_pyfunc_op_equals(route, "x")) {
                _pymeth_extend.call(pts, ([[_pyfunc_op_add(x, u) / 2, v], [_pyfunc_op_add(x, u) / 2, y]]));
            }
            if (_pyfunc_op_equals(route, "y")) {
                _pymeth_extend.call(pts, ([[u, _pyfunc_op_add(y, v) / 2], [x, _pyfunc_op_add(y, v) / 2]]));
            }
            if (_pyfunc_op_equals(route, "hv")) {
                _pymeth_append.call(pts, [x, v]);
            }
            if (_pyfunc_op_equals(route, "vh")) {
                _pymeth_append.call(pts, [u, y]);
            }
        }
        _pymeth_append.call(pts, q);
    } else {
        stub21_seq = d["points"];
        if ((typeof stub21_seq === "object") && (!Array.isArray(stub21_seq))) { stub21_seq = Object.keys(stub21_seq);}
        for (stub22_itr = 0; stub22_itr < stub21_seq.length; stub22_itr += 1) {
            point = stub21_seq[stub22_itr];
            _pymeth_append.call(pts, ([_pyfunc_op_add(point[0], g["x"]), _pyfunc_op_add(point[1], g["y"])]));
        }
    }
    coords = [];
    stub23_seq = pts;
    if ((typeof stub23_seq === "object") && (!Array.isArray(stub23_seq))) { stub23_seq = Object.keys(stub23_seq);}
    for (stub24_itr = 0; stub24_itr < stub23_seq.length; stub24_itr += 1) {
        p = stub23_seq[stub24_itr];
        if ((((!_pyfunc_truthy(coords))) || (!_pyfunc_op_equals(p, coords[coords.length -1])))) {
            _pymeth_append.call(coords, p);
        }
    }
    if ((coords.length < 2)) {
        _pymeth_append.call(notices, ([d["id"], "short", ""]));
        _pymeth_append.call(coords, ([(coords[0][0]) + 0.05, coords[0][1]]));
    }
    arrow = _pymeth_get.call(d, "arrow", ((_pyfunc_truthy(link))? (3.4) : (0)));
    tip = [];
    if ((arrow > 0)) {
        a = coords[coords.length -2];
        b = coords[coords.length -1];
        dx = b[0] - a[0];
        dy = b[1] - a[1];
        length = Math.pow((_pyfunc_op_add(_pyfunc_op_mult(dx, dx), _pyfunc_op_mult(dy, dy))), 0.5);
        if ((length < arrow)) {
            _pymeth_append.call(notices, ([d["id"], "short", ""]));
        }
        scale = Math.min(arrow, length) / (Math.max((1e-06), length));
        dx = _pyfunc_op_mult(dx, scale);
        dy = _pyfunc_op_mult(dy, scale);
        tip = [b, [(b[0] - dx) - _pyfunc_op_mult(0.4, dy), _pyfunc_op_add((b[1] - dy), _pyfunc_op_mult(0.4, dx))], [_pyfunc_op_add((b[0] - dx), _pyfunc_op_mult(0.4, dy)), (b[1] - dy) - _pyfunc_op_mult(0.4, dx)]];
    }
    box = [];
    lw = _pymeth_get.call(d, "lw", 0.8);
    stub25_seq = _pyfunc_op_add(coords, tip);
    if ((typeof stub25_seq === "object") && (!Array.isArray(stub25_seq))) { stub25_seq = Object.keys(stub25_seq);}
    for (stub26_itr = 0; stub26_itr < stub25_seq.length; stub26_itr += 1) {
        a = stub25_seq[stub26_itr];
        box = merged(box, [a[0] - (lw / 2), a[1] - (lw / 2), _pyfunc_op_add(a[0], (lw / 2)), _pyfunc_op_add(a[1], (lw / 2))]);
    }
    put(g, "line", ({kind: "path", pts: coords, stroke: ink(doc, _pymeth_get.call(d, "stroke", "#243747")), fill: ink(doc, _pymeth_get.call(d, "fill", "")), lw: lw, tip: tip, dash: _pymeth_get.call(d, "dash", false), box: box}));
    return null;
};

render_model = function flx_render_model (doc, fonts) {
    var b, d, err_2, err_3, g, groups, key, kind, memo, notices, phase, specs, stub27_seq, stub28_itr, stub29_seq, stub30_itr, stub31_seq, stub32_itr;
    specs = ({});
    groups = ({});
    memo = ({});
    notices = [];
    if (((doc["width"] <= 0) || (doc["height"] <= 0))) {
        throw _pyfunc_op_error('ValueError', "Canvas dimensions must be positive");
    }
    stub27_seq = doc["nodes"];
    if ((typeof stub27_seq === "object") && (!Array.isArray(stub27_seq))) { stub27_seq = Object.keys(stub27_seq);}
    for (stub28_itr = 0; stub28_itr < stub27_seq.length; stub28_itr += 1) {
        d = stub27_seq[stub28_itr];
        if (_pyfunc_op_contains(d["id"], specs)) {
            throw _pyfunc_op_error('ValueError', ("Duplicate ID: " + d["id"]));
        }
        if ((!_pyfunc_op_contains(d["kind"], ["rect", "dot", "grid", "image", "vector", "encoder", "link", "path", "label"]))) {
            throw _pyfunc_op_error('ValueError', ("Unknown object type: " + d["kind"]));
        }
        if ((_pyfunc_op_contains(d["kind"], ["rect", "dot", "grid", "image", "vector", "encoder"]) && ((Math.min(d["w"], d["h"]) <= 0)))) {
            throw _pyfunc_op_error('ValueError', ("Nonpositive dimensions: " + d["id"]));
        }
        if ((_pyfunc_op_equals(d["kind"], "grid") && (((Math.min(_pymeth_get.call(d, "rows", 4), _pymeth_get.call(d, "cols", 4))) < 1)))) {
            throw _pyfunc_op_error('ValueError', ("Grid needs rows and columns: " + d["id"]));
        }
        specs[d["id"]] = d;
    }
    stub31_seq = [0, 1];
    if ((typeof stub31_seq === "object") && (!Array.isArray(stub31_seq))) { stub31_seq = Object.keys(stub31_seq);}
    for (stub32_itr = 0; stub32_itr < stub31_seq.length; stub32_itr += 1) {
        phase = stub31_seq[stub32_itr];
        stub29_seq = doc["nodes"];
        if ((typeof stub29_seq === "object") && (!Array.isArray(stub29_seq))) { stub29_seq = Object.keys(stub29_seq);}
        for (stub30_itr = 0; stub30_itr < stub29_seq.length; stub30_itr += 1) {
            d = stub29_seq[stub30_itr];
            key = d["id"];
            kind = d["kind"];
            if ((((_pyfunc_op_equals(kind, "link") && _pyfunc_op_equals(phase, 0))) || (((!_pyfunc_op_equals(kind, "link"))) && _pyfunc_op_equals(phase, 1)))) {
                continue;
            }
            g = ({id: key, kind: kind, parts: [], partbox: ({}), box: [], x: position(key, "x", specs, memo, []), y: position(key, "y", specs, memo, [])});
            if (_pyfunc_op_equals(kind, "label")) {
                label_parts(doc, fonts, g, d, notices);
            } else if (_pyfunc_op_equals(kind, "vector")) {
                vector_parts(doc, g, d);
            } else if ((_pyfunc_op_equals(kind, "path") || _pyfunc_op_equals(kind, "link"))) {
                connector(doc, g, d, specs, groups, notices);
            } else {
                shapes(doc, g, d, notices);
            }
            groups[key] = g;
            b = g["box"];
            if ((((Math.min(b[0], b[1]) < (-0.01))) || ((b[2] > (doc["width"] + 0.01))) || (b[3] > (doc["height"] + 0.01)))) {
                _pymeth_append.call(notices, [key, "bounds", ""]);
            }
        }
    }
    return ({groups: groups, notices: notices});
};

coordtext = function flx_coordtext (points) {
    var pt, segments, stub33_seq, stub34_itr;
    segments = [];
    stub33_seq = points;
    if ((typeof stub33_seq === "object") && (!Array.isArray(stub33_seq))) { stub33_seq = Object.keys(stub33_seq);}
    for (stub34_itr = 0; stub34_itr < stub33_seq.length; stub34_itr += 1) {
        pt = stub33_seq[stub34_itr];
        _pymeth_append.call(segments, ((num(pt[0]) + ",") + num(pt[1])));
    }
    return _pymeth_join.call(" ", segments);
};

vector_piece = function flx_vector_piece (p, uid, fonts, images, live) {
    var f, family, fill, k, line, shape, style, tag;
    k = p["kind"];
    tag = ((" id=\"") + esc(uid)) + ("\"");
    if (_pyfunc_op_equals(k, "text")) {
        f = fonts[p["face"]];
        family = f["family"];
        if (_pyfunc_truthy(live)) {
            family = (("Studio" + p["face"]) + ", ") + family;
        }
        return ((((((((((((((((("<text" + tag) + (" xml:space=\"preserve\" x=\"")) + num(p["x"])) + ("\" y=\"")) + num(p["base"])) + ("\" font-family=\"")) + esc(family)) + ("\" font-style=\"")) + ((_pyfunc_truthy(p["italic"]))? ("italic") : ("normal"))) + ("\" font-size=\"")) + num(p["size"])) + ("\" font-weight=\"")) + ((_pyfunc_truthy(p["bold"]))? ("700") : ("400"))) + ("\" fill=\"")) + esc(p["color"])) + ("\">")) + esc(p["text"])) + "</text>";
    }
    if (_pyfunc_op_equals(k, "image")) {
        return ((((((((((("<image" + tag) + (" x=\"")) + num(p["x"])) + ("\" y=\"")) + num(p["y"])) + ("\" width=\"")) + num(p["w"])) + ("\" height=\"")) + num(p["h"])) + ("\" xlink:href=\"")) + esc(images[p["file"]]["uri"])) + ("\"/>");
    }
    fill = _pymeth_get.call(p, "fill", "");
    style = ((((((" fill=\"") + (esc(_pyfunc_truthy(fill) || "none"))) + ("\" stroke=\"")) + (esc((_pyfunc_truthy(_pymeth_get.call(p, "stroke", ""))) || "none"))) + ("\" stroke-width=\"")) + num(p["lw"])) + ("\"");
    if (_pyfunc_truthy(_pymeth_get.call(p, "dash", false))) {
        style += " stroke-dasharray=\"3 2\"";
    }
    if (_pyfunc_op_equals(k, "dot")) {
        return (_pyfunc_op_add(((_pyfunc_op_add(((_pyfunc_op_add(((_pyfunc_op_add((((("<ellipse" + tag) + (" cx=\"")) + (num(_pyfunc_op_add(p["x"], (p["w"] / 2))))) + ("\" cy=\"")), (num(_pyfunc_op_add(p["y"], (p["h"] / 2)))))) + ("\" rx=\"")), num(p["w"] / 2))) + ("\" ry=\"")), num(p["h"] / 2))) + ("\"")), style)) + "/>";
    }
    if (_pyfunc_op_equals(k, "rect")) {
        return ((((((((((("<rect" + tag) + (" x=\"")) + num(p["x"])) + ("\" y=\"")) + num(p["y"])) + ("\" width=\"")) + num(p["w"])) + ("\" height=\"")) + num(p["h"])) + ("\"")) + style) + "/>";
    }
    shape = (_pyfunc_truthy(fill))? ("polygon") : ("polyline");
    line = (((((("<" + shape) + tag) + (" points=\"")) + coordtext(p["pts"])) + ("\"")) + style) + "/>";
    if (_pyfunc_truthy(_pymeth_get.call(p, "tip", []))) {
        line = _pyfunc_op_add(line, (((((("<polygon id=\"") + esc(uid)) + ("--tip\" points=\"")) + coordtext(p["tip"])) + ("\" fill=\"")) + esc(p["stroke"])) + ("\"/>"));
    }
    return line;
};

group_svg = function flx_group_svg (g, fonts, images, live) {
    var ident, key, out, p, seen, stub35_seq, stub36_itr;
    out = [(("<g id=\"") + esc(g["id"])) + ("\">")];
    seen = ({});
    stub35_seq = g["parts"];
    if ((typeof stub35_seq === "object") && (!Array.isArray(stub35_seq))) { stub35_seq = Object.keys(stub35_seq);}
    for (stub36_itr = 0; stub36_itr < stub35_seq.length; stub36_itr += 1) {
        p = stub35_seq[stub36_itr];
        key = p["part"];
        ident = (g["id"] + "--") + key;
        if (_pyfunc_op_contains(key, seen)) {
            ident = _pyfunc_op_add(ident, "--fragment" + _pyfunc_str(seen[key]));
        }
        seen[key] = _pymeth_get.call(seen, key, 0) + 1;
        _pymeth_append.call(out, vector_piece(p, ident, fonts, images, live));
    }
    _pymeth_append.call(out, "</g>");
    return _pymeth_join.call("", out);
};

as_svg = function flx_as_svg (doc, scene, fonts, images) {
    var d, h, output, stub37_seq, stub38_itr, w;
    w = num(doc["width"]);
    h = num(doc["height"]);
    output = [(((((((("<svg xmlns=\"http://www.w3.org/2000/svg\" xmlns:xlink=\"http://www.w3.org/1999/xlink\" width=\"") + w) + ("pt\" height=\"")) + h) + ("pt\" viewBox=\"0 0 ")) + w) + " ") + h) + ("\" stroke-linejoin=\"round\" style=\"font-kerning:none;font-variant-ligatures:none\">")];
    _pymeth_append.call(output, (("<title>" + esc(doc["title"])) + "</title>"));
    _pymeth_append.call(output, ((((("<rect width=\"") + w) + ("\" height=\"")) + h) + ("\" fill=\"#ffffff\"/>")));
    stub37_seq = doc["nodes"];
    if ((typeof stub37_seq === "object") && (!Array.isArray(stub37_seq))) { stub37_seq = Object.keys(stub37_seq);}
    for (stub38_itr = 0; stub38_itr < stub37_seq.length; stub38_itr += 1) {
        d = stub37_seq[stub38_itr];
        if ((!_pyfunc_truthy(_pymeth_get.call(d, "hidden", false)))) {
            _pymeth_append.call(output, group_svg(scene["groups"][d["id"]], fonts, images, false));
        }
    }
    _pymeth_append.call(output, "</svg>");
    return _pymeth_join.call("\n", output) + "\n";
};

pdf_color = function flx_pdf_color (c) {
    var digits, h, i, stub39_seq, stub40_itr, values;
    digits = "0123456789ABCDEF";
    h = _pymeth_upper.call(c);
    values = [];
    stub39_seq = [1, 3, 5];
    if ((typeof stub39_seq === "object") && (!Array.isArray(stub39_seq))) { stub39_seq = Object.keys(stub39_seq);}
    for (stub40_itr = 0; stub40_itr < stub39_seq.length; stub40_itr += 1) {
        i = stub39_seq[stub40_itr];
        _pymeth_append.call(values, (num((_pyfunc_op_add((_pyfunc_op_mult(_pymeth_find.call(digits, h[i]), 16)), _pymeth_find.call(digits, h[i + 1]))) / 255)));
    }
    return _pymeth_join.call(" ", values);
};

pdfref = function flx_pdfref (n) {
    return _pyfunc_str(n) + " 0 R";
};

pdfstream = function flx_pdfstream (attrs, data) {
    return ((((("<< " + attrs) + " /Length ") + _pyfunc_str(data.length)) + " >>\nstream\n") + data) + "\nendstream";
};

pdfadd = function flx_pdfadd (objects, body) {
    _pymeth_append.call(objects, body);
    return pdfref(objects.length);
};

pdf_font = function flx_pdf_font (objects, f, glyphs) {
    var bbox, block, cid, cmap, codes, desc, font_name, g, k, key, maps, stream, stub41_seq, stub42_itr, stub43_seq, unicode_ref, v, widths;
    font_name = "/" + f["post"];
    stream = pdfadd(objects, pdfstream("/Filter /FlateDecode /Length1 " + _pyfunc_str(f["bytes"]), unpack(f["file"])));
    bbox = [];
    stub41_seq = f["box"];
    if ((typeof stub41_seq === "object") && (!Array.isArray(stub41_seq))) { stub41_seq = Object.keys(stub41_seq);}
    for (stub42_itr = 0; stub42_itr < stub41_seq.length; stub42_itr += 1) {
        v = stub41_seq[stub42_itr];
        _pymeth_append.call(bbox, num(v));
    }
    desc = pdfadd(objects, ((((((((((((("<< /Type /FontDescriptor /FontName " + font_name) + " /Flags 4 /FontBBox [") + _pymeth_join.call(" ", bbox)) + "] /ItalicAngle ") + num(f["angle"])) + " /Ascent ") + num(f["ascent"])) + " /Descent ") + num(f["descent"])) + " /CapHeight ") + num(f["ascent"])) + " /StemV 80 /FontFile2 ") + stream) + " >>");
    widths = [];
    maps = [];
    codes = [];
    stub43_seq = glyphs;
    for (key in stub43_seq) {
        if (!stub43_seq.hasOwnProperty(key)){ continue; }
        g = glyphs[key];
        _pymeth_append.call(widths, (((_pyfunc_str(g[1]) + " [") + num(g[0])) + "]"));
        _pymeth_append.call(codes, (((("<" + g[2]) + "> <") + g[3]) + ">"));
    }
    for (k = 0; k < codes.length; k += 90) {
        block = codes.slice(k,k + 90);
        _pymeth_append.call(maps, (((_pyfunc_str(block.length) + " beginbfchar\n") + _pymeth_join.call("\n", block)) + "\nendbfchar"));
    }
    cmap = ("/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def\n/CMapName /FigureUnicode def\n/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n" + _pymeth_join.call("\n", maps)) + "\nendcmap\nCMapName currentdict /CMap defineresource pop\nend end";
    unicode_ref = pdfadd(objects, pdfstream("", cmap));
    cid = pdfadd(objects, ((((("<< /Type /Font /Subtype /CIDFontType2 /BaseFont " + font_name) + " /CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> /FontDescriptor ") + desc) + " /CIDToGIDMap /Identity /W [") + _pymeth_join.call(" ", widths)) + "] >>");
    return pdfadd(objects, ((((("<< /Type /Font /Subtype /Type0 /BaseFont " + font_name) + " /Encoding /Identity-H /DescendantFonts [") + cid) + "] /ToUnicode ") + unicode_ref) + " >>");
};

pdf_image = function flx_pdf_image (objects, pic) {
    var info, ref, transparency;
    info = ((("/Type /XObject /Subtype /Image /Width " + _pyfunc_str(pic["w"])) + " /Height ") + _pyfunc_str(pic["h"])) + " /BitsPerComponent 8 /Filter /FlateDecode ";
    transparency = "";
    if (_pyfunc_truthy(_pymeth_get.call(pic, "alpha", ""))) {
        ref = pdfadd(objects, pdfstream(info + "/ColorSpace /DeviceGray", unpack(pic["alpha"])));
        transparency = " /SMask " + ref;
    }
    return pdfadd(objects, pdfstream((info + "/ColorSpace /DeviceRGB") + transparency, unpack(pic["rgb"])));
};

pdf_path = function flx_pdf_path (points, h) {
    var i, p, res;
    res = [];
    for (i = 0; i < points.length; i += 1) {
        p = points[i];
        _pymeth_append.call(res, (((num(p[0]) + " ") + num(h - p[1])) + ((_pyfunc_op_equals(i, 0))? (" m") : (" l"))));
    }
    return _pymeth_join.call(" ", res);
};

ellipse_path = function flx_ellipse_path (x, y, w, h) {
    var a, dx, dy, k, result, s, stub44_seq, stub45_itr, stub46_seq, stub47_itr, u, v;
    u = w / 2;
    v = h / 2;
    x = _pyfunc_op_add(x, u);
    y = _pyfunc_op_add(y, v);
    dx = _pyfunc_op_mult(0.55228474983, u);
    dy = _pyfunc_op_mult(0.55228474983, v);
    result = [(_pyfunc_op_add(((num(_pyfunc_op_add(x, u))) + " "), num(y))) + " m"];
    stub46_seq = [[_pyfunc_op_add(x, u), _pyfunc_op_add(y, dy), _pyfunc_op_add(x, dx), _pyfunc_op_add(y, v), x, _pyfunc_op_add(y, v)], [x - dx, _pyfunc_op_add(y, v), x - u, _pyfunc_op_add(y, dy), x - u, y], [x - u, y - dy, x - dx, y - v, x, y - v], [_pyfunc_op_add(x, dx), y - v, _pyfunc_op_add(x, u), y - dy, _pyfunc_op_add(x, u), y]];
    if ((typeof stub46_seq === "object") && (!Array.isArray(stub46_seq))) { stub46_seq = Object.keys(stub46_seq);}
    for (stub47_itr = 0; stub47_itr < stub46_seq.length; stub47_itr += 1) {
        a = stub46_seq[stub47_itr];
        s = [];
        stub44_seq = a;
        if ((typeof stub44_seq === "object") && (!Array.isArray(stub44_seq))) { stub44_seq = Object.keys(stub44_seq);}
        for (stub45_itr = 0; stub45_itr < stub44_seq.length; stub45_itr += 1) {
            k = stub44_seq[stub45_itr];
            _pymeth_append.call(s, num(k));
        }
        _pymeth_append.call(result, (_pymeth_join.call(" ", s) + " c"));
    }
    return _pymeth_join.call(" ", result) + " h";
};

as_pdf = function flx_as_pdf (doc, scene, fonts, images) {
    var c, codes, commands, d, file, fill, fk, font_entries, font_order, gid, glyphs, h, i, img_order, info, key, kind, line, objects, offset, ops, p, padded, pdf, pic_refs, picture_entries, stub48_seq, stub49_itr, stub50_seq, stub51_itr, stub52_seq, stub53_itr, stub54_seq, stub55_itr, stub56_seq, stub57_itr, xref;
    h = doc["height"];
    objects = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>", ""];
    font_order = [];
    glyphs = ({});
    pic_refs = ({});
    img_order = [];
    ops = ["1 j"];
    stub52_seq = doc["nodes"];
    if ((typeof stub52_seq === "object") && (!Array.isArray(stub52_seq))) { stub52_seq = Object.keys(stub52_seq);}
    for (stub53_itr = 0; stub53_itr < stub52_seq.length; stub53_itr += 1) {
        d = stub52_seq[stub53_itr];
        if (_pyfunc_truthy(_pymeth_get.call(d, "hidden", false))) {
            continue;
        }
        stub50_seq = scene["groups"][d["id"]]["parts"];
        if ((typeof stub50_seq === "object") && (!Array.isArray(stub50_seq))) { stub50_seq = Object.keys(stub50_seq);}
        for (stub51_itr = 0; stub51_itr < stub50_seq.length; stub51_itr += 1) {
            p = stub50_seq[stub51_itr];
            kind = p["kind"];
            if (_pyfunc_op_equals(kind, "text")) {
                fk = p["face"];
                if ((!_pyfunc_op_contains(fk, font_order))) {
                    _pymeth_append.call(font_order, fk);
                    glyphs[fk] = ({});
                }
                codes = [];
                stub48_seq = p["text"];
                if ((typeof stub48_seq === "object") && (!Array.isArray(stub48_seq))) { stub48_seq = Object.keys(stub48_seq);}
                for (stub49_itr = 0; stub49_itr < stub48_seq.length; stub49_itr += 1) {
                    c = stub48_seq[stub49_itr];
                    info = fonts[fk]["widths"][c];
                    gid = info[1];
                    _pymeth_append.call(codes, gid);
                    glyphs[fk]["g" + gid] = [info[0], info[3], gid, info[2]];
                }
                _pymeth_append.call(ops, (((((((((((("BT /" + fk) + " ") + num(p["size"])) + " Tf ") + pdf_color(p["color"])) + " rg 1 0 0 1 ") + num(p["x"])) + " ") + num(h - p["base"])) + " Tm <") + _pymeth_join.call("", codes)) + "> Tj ET"));
                continue;
            }
            if (_pyfunc_op_equals(kind, "image")) {
                file = p["file"];
                if ((!_pyfunc_op_contains(file, pic_refs))) {
                    pic_refs[file] = "Im" + _pyfunc_str(img_order.length);
                    _pymeth_append.call(img_order, file);
                }
                _pymeth_append.call(ops, (((((((((("q " + num(p["w"])) + " 0 0 ") + num(p["h"])) + " ") + num(p["x"])) + " ") + (num((h - p["y"]) - p["h"]))) + " cm /") + pic_refs[file]) + " Do Q"));
                continue;
            }
            line = _pymeth_get.call(p, "stroke", "");
            fill = _pymeth_get.call(p, "fill", "");
            if (_pyfunc_truthy(fill)) {
                _pymeth_append.call(ops, (pdf_color(fill) + " rg"));
            }
            if (_pyfunc_truthy(line)) {
                _pymeth_append.call(ops, ((((pdf_color(line) + " RG ") + num(p["lw"])) + " w ") + ((_pyfunc_truthy(_pymeth_get.call(p, "dash", false)))? ("[3 2] 0 d") : ("[] 0 d"))));
            }
            if (_pyfunc_op_equals(kind, "rect")) {
                _pymeth_append.call(ops, (((((((num(p["x"]) + " ") + (num((h - p["y"]) - p["h"]))) + " ") + num(p["w"])) + " ") + num(p["h"])) + " re"));
            }
            if (_pyfunc_op_equals(kind, "dot")) {
                _pymeth_append.call(ops, (ellipse_path(p["x"], (h - p["y"]) - p["h"], p["w"], p["h"])));
            }
            if (_pyfunc_op_equals(kind, "path")) {
                _pymeth_append.call(ops, (_pyfunc_op_add(pdf_path(p["pts"], h), ((_pyfunc_truthy(fill))? (" h") : ("")))));
            }
            _pymeth_append.call(ops, (((_pyfunc_truthy(fill) && _pyfunc_truthy(line)))? ("B") : ((_pyfunc_truthy(fill))? ("f") : ((_pyfunc_truthy(line))? ("S") : ("n")))));
            if (_pyfunc_truthy(_pymeth_get.call(p, "tip", []))) {
                _pymeth_append.call(ops, (((pdf_color(line) + " rg ") + pdf_path(p["tip"], h)) + " h f"));
            }
        }
    }
    commands = pdfadd(objects, pdfstream("", _pymeth_join.call("\n", ops)));
    font_entries = [];
    picture_entries = [];
    stub54_seq = font_order;
    if ((typeof stub54_seq === "object") && (!Array.isArray(stub54_seq))) { stub54_seq = Object.keys(stub54_seq);}
    for (stub55_itr = 0; stub55_itr < stub54_seq.length; stub55_itr += 1) {
        key = stub54_seq[stub55_itr];
        _pymeth_append.call(font_entries, ((("/" + key) + " ") + pdf_font(objects, fonts[key], glyphs[key])));
    }
    stub56_seq = img_order;
    if ((typeof stub56_seq === "object") && (!Array.isArray(stub56_seq))) { stub56_seq = Object.keys(stub56_seq);}
    for (stub57_itr = 0; stub57_itr < stub56_seq.length; stub57_itr += 1) {
        file = stub56_seq[stub57_itr];
        _pymeth_append.call(picture_entries, ((("/" + pic_refs[file]) + " ") + pdf_image(objects, images[file])));
    }
    objects[2] = ((((((((("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 " + num(doc["width"])) + " ") + num(h)) + "] /Resources << /Font << ") + _pymeth_join.call(" ", font_entries)) + " >> /XObject << ") + _pymeth_join.call(" ", picture_entries)) + " >> >> /Contents ") + commands) + " >>";
    pdf = "%PDF-1.7\n%\u00e2\u00e3\u00cf\u00d3\n";
    xref = ["0000000000 65535 f "];
    for (i = 0; i < objects.length; i += 1) {
        padded = "0000000000" + _pyfunc_str(pdf.length);
        _pymeth_append.call(xref, (padded.slice(padded.length - 10) + " 00000 n "));
        pdf = _pyfunc_op_add(pdf, (((_pyfunc_str((i + 1))) + " 0 obj\n") + objects[i]) + "\nendobj\n");
    }
    offset = pdf.length;
    pdf = _pyfunc_op_add(pdf, ((((((("xref\n0 " + _pyfunc_str(xref.length)) + "\n") + _pymeth_join.call("\n", xref)) + "\ntrailer\n<< /Size ") + _pyfunc_str(xref.length)) + " /Root 1 0 R >>\nstartxref\n") + _pyfunc_str(offset)) + "\n%%EOF\n");
    return pdf;
};

segment_hits_label = function flx_segment_hits_label (a, b, box) {
    var hi, i, left, lo, right, s, t, v;
    lo = 0;
    hi = 1;
    for (i = 0; i < 2; i += 1) {
        v = b[i] - a[i];
        left = box[i] - 0.16;
        right = box[i + 2] + 0.16;
        if ((_pyfunc_abs(v) < (1e-06))) {
            if (((a[i] < left) || (a[i] > right))) {
                return false;
            }
        } else {
            s = (left - a[i]) / v;
            t = (right - a[i]) / v;
            lo = Math.max(lo, Math.min(s, t));
            hi = Math.min(hi, Math.max(s, t));
            if ((lo > hi)) {
                return false;
            }
        }
    }
    return true;
};

layout_review = function flx_layout_review (doc, scene) {
    var b, c, end, g, groups, j, key, kind, labels, lines, n, notice, obstacles, other, piece, pts, results, seen, stub58_seq, stub59_itr, stub60_seq, stub61_itr, stub62_seq, stub63_itr, stub64_seq, stub65_itr, stub66_seq, stub67_itr, stub68_seq, stub69_itr, stub70_seq, stub71_itr, stub72_seq, stub73_itr, target;
    groups = scene["groups"];
    seen = ({});
    obstacles = [];
    lines = [];
    labels = [];
    results = [];
    stub58_seq = doc["nodes"];
    if ((typeof stub58_seq === "object") && (!Array.isArray(stub58_seq))) { stub58_seq = Object.keys(stub58_seq);}
    for (stub59_itr = 0; stub59_itr < stub58_seq.length; stub59_itr += 1) {
        n = stub58_seq[stub59_itr];
        if (_pyfunc_truthy(_pymeth_get.call(n, "hidden", false))) {
            continue;
        }
        key = n["id"];
        seen[key] = true;
        kind = n["kind"];
        if (_pyfunc_op_equals(kind, "label")) {
            _pymeth_append.call(labels, key);
        }
        if (_pyfunc_op_contains(kind, ["label", "image"])) {
            _pymeth_append.call(obstacles, key);
        }
        if ((_pyfunc_op_equals(kind, "link") || (_pyfunc_op_equals(kind, "path") && (((_pyfunc_truthy(_pymeth_get.call(n, "guard", false))) || (_pymeth_get.call(n, "arrow", 0) > 0)))))) {
            _pymeth_append.call(lines, n);
        }
    }
    stub60_seq = scene["notices"];
    if ((typeof stub60_seq === "object") && (!Array.isArray(stub60_seq))) { stub60_seq = Object.keys(stub60_seq);}
    for (stub61_itr = 0; stub61_itr < stub60_seq.length; stub61_itr += 1) {
        notice = stub60_seq[stub61_itr];
        if (_pyfunc_op_contains(notice[0], seen)) {
            _pymeth_append.call(results, notice);
        }
    }
    stub68_seq = labels;
    if ((typeof stub68_seq === "object") && (!Array.isArray(stub68_seq))) { stub68_seq = Object.keys(stub68_seq);}
    for (stub69_itr = 0; stub69_itr < stub68_seq.length; stub69_itr += 1) {
        key = stub68_seq[stub69_itr];
        g = groups[key];
        b = g["box"];
        stub62_seq = obstacles;
        if ((typeof stub62_seq === "object") && (!Array.isArray(stub62_seq))) { stub62_seq = Object.keys(stub62_seq);}
        for (stub63_itr = 0; stub63_itr < stub62_seq.length; stub63_itr += 1) {
            other = stub62_seq[stub63_itr];
            if ((_pyfunc_op_equals(key, other) || (((_pyfunc_op_equals((groups[other]["kind"]), "label"))) && (key > other)))) {
                continue;
            }
            c = groups[other]["box"];
            if (((((Math.min(b[2], c[2]) - Math.max(b[0], c[0])) > 0.11)) && (((Math.min(b[3], c[3]) - Math.max(b[1], c[1])) > 0.11)))) {
                _pymeth_append.call(results, [key, "touch", other]);
            }
        }
        stub64_seq = lines;
        if ((typeof stub64_seq === "object") && (!Array.isArray(stub64_seq))) { stub64_seq = Object.keys(stub64_seq);}
        for (stub65_itr = 0; stub65_itr < stub64_seq.length; stub65_itr += 1) {
            n = stub64_seq[stub65_itr];
            pts = groups[n["id"]]["parts"][0]["pts"];
            for (j = 1; j < pts.length; j += 1) {
                if (_pyfunc_truthy(segment_hits_label(pts[j - 1], pts[j], b))) {
                    _pymeth_append.call(results, ([key, "wire", n["id"]]));
                    break;
                }
            }
        }
        stub66_seq = g["parts"];
        if ((typeof stub66_seq === "object") && (!Array.isArray(stub66_seq))) { stub66_seq = Object.keys(stub66_seq);}
        for (stub67_itr = 0; stub67_itr < stub66_seq.length; stub67_itr += 1) {
            piece = stub66_seq[stub67_itr];
            if ((piece["size"] < 6)) {
                _pymeth_append.call(results, [key, "tiny", ""]);
                break;
            }
        }
    }
    stub72_seq = lines;
    if ((typeof stub72_seq === "object") && (!Array.isArray(stub72_seq))) { stub72_seq = Object.keys(stub72_seq);}
    for (stub73_itr = 0; stub73_itr < stub72_seq.length; stub73_itr += 1) {
        n = stub72_seq[stub73_itr];
        if (_pyfunc_op_equals(n["kind"], "link")) {
            stub70_seq = ["a", "b"];
            if ((typeof stub70_seq === "object") && (!Array.isArray(stub70_seq))) { stub70_seq = Object.keys(stub70_seq);}
            for (stub71_itr = 0; stub71_itr < stub70_seq.length; stub71_itr += 1) {
                end = stub70_seq[stub71_itr];
                target = _pymeth_split.call(((_pymeth_split.call(n[end], ".")[0])), "--")[0];
                if ((!_pyfunc_op_contains(target, seen))) {
                    _pymeth_append.call(results, ([n["id"], "hidden", target]));
                    break;
                }
            }
        }
    }
    return results;
};

crossing_point = function flx_crossing_point (a, b, c, d) {
    var det, f, t, u, v, w, x, y, z;
    u = b[0] - a[0];
    v = b[1] - a[1];
    w = d[0] - c[0];
    z = d[1] - c[1];
    det = _pyfunc_op_mult(u, z) - _pyfunc_op_mult(v, w);
    if ((_pyfunc_abs(det) < (1e-05))) {
        return [];
    }
    x = c[0] - a[0];
    y = c[1] - a[1];
    f = (_pyfunc_op_mult(x, z) - _pyfunc_op_mult(y, w)) / det;
    t = (_pyfunc_op_mult(x, v) - _pyfunc_op_mult(y, u)) / det;
    if (((((_pyfunc_op_mult((Math.min(f, (1 - f))), (Math.max(_pyfunc_abs(u), _pyfunc_abs(v))))) < 0.18)) || ((_pyfunc_op_mult((Math.min(t, (1 - t))), (Math.max(_pyfunc_abs(w), _pyfunc_abs(z))))) < 0.18))) {
        return [];
    }
    return [_pyfunc_op_add(a[0], _pyfunc_op_mult(f, u)), _pyfunc_op_add(a[1], _pyfunc_op_mult(f, v))];
};

flow_advice = function flx_flow_advice (doc, scene) {
    var a, b, crossings, dx, dy, i, item, k, kind, obj, path, prev, q, reports, seg, stub74_seq, stub75_itr, stub76_seq, stub77_itr, tag;
    reports = [];
    crossings = ({});
    prev = [];
    stub76_seq = doc["nodes"];
    if ((typeof stub76_seq === "object") && (!Array.isArray(stub76_seq))) { stub76_seq = Object.keys(stub76_seq);}
    for (stub77_itr = 0; stub77_itr < stub76_seq.length; stub77_itr += 1) {
        obj = stub76_seq[stub77_itr];
        if (_pyfunc_truthy(_pymeth_get.call(obj, "hidden", false))) {
            continue;
        }
        kind = obj["kind"];
        if ((((!_pyfunc_op_equals(kind, "link"))) && ((((!_pyfunc_op_equals(kind, "path"))) || (_pymeth_get.call(obj, "arrow", 0) <= 0))))) {
            continue;
        }
        k = obj["id"];
        path = scene["groups"][k]["parts"][0]["pts"];
        for (i = 1; i < path.length; i += 1) {
            a = path[i - 1];
            b = path[i];
            dx = _pyfunc_abs((b[0] - a[0]));
            dy = _pyfunc_abs((b[1] - a[1]));
            if (((path.length == 2) && ((0.35 < Math.min(dx, dy))) && ((Math.min(dx, dy) < 2.6)) && ((Math.max(dx, dy) >= 8)) && (((Math.min(dx, dy) / Math.max(dx, dy)) < 0.17)))) {
                _pymeth_append.call(reports, (["tilt", k, "", _pyfunc_op_mult(_pyfunc_op_add(a[0], b[0]), 0.5), _pyfunc_op_mult(_pyfunc_op_add(a[1], b[1]), 0.5)]));
            }
            if (((prev.length >= 1200) || (reports.length >= 160))) {
                _pymeth_append.call(reports, ["limit", k, "", 0, 0]);
                return reports;
            }
            stub74_seq = prev;
            if ((typeof stub74_seq === "object") && (!Array.isArray(stub74_seq))) { stub74_seq = Object.keys(stub74_seq);}
            for (stub75_itr = 0; stub75_itr < stub74_seq.length; stub75_itr += 1) {
                seg = stub74_seq[stub75_itr];
                if ((!_pyfunc_op_equals(seg[0], k))) {
                    q = crossing_point(a, b, seg[1], seg[2]);
                    if ((q.length > 0)) {
                        tag = ((_pyfunc_str((_pyfunc_int((_pyfunc_op_mult(q[0], 10) + 0.5))))) + ":") + (_pyfunc_str((_pyfunc_int((_pyfunc_op_mult(q[1], 10) + 0.5)))));
                        item = ["cross", seg[0], k, q[0], q[1]];
                        if (_pyfunc_op_contains(tag, crossings)) {
                            reports[crossings[tag]] = item;
                        } else {
                            crossings[tag] = reports.length;
                            _pymeth_append.call(reports, item);
                        }
                        if ((reports.length >= 160)) {
                            _pymeth_append.call(reports, ["limit", k, "", 0, 0]);
                            return reports;
                        }
                    }
                }
            }
            _pymeth_append.call(prev, [k, a, b]);
        }
    }
    return reports;
};

inspector_value = function flx_inspector_value (doc, node, key) {
    if (_pyfunc_op_equals(key, "font")) {
        return _pymeth_get.call(node, "font", doc["font"]);
    }
    if (_pyfunc_op_equals(key, "size")) {
        return getsize(doc, _pymeth_get.call(node, key, "body"));
    }
    if (_pyfunc_op_equals(key, "bold")) {
        return _pymeth_get.call(node, "bold", false);
    }
    if (_pyfunc_op_equals(key, "lw")) {
        return _pymeth_get.call(node, key, ((_pyfunc_op_contains(node["kind"], ["link", "path"]))? (0.8) : (0.5)));
    }
    if (_pyfunc_op_equals(key, "color")) {
        return _pymeth_upper.call(((ink(doc, _pymeth_get.call(node, key, "#000000")))));
    }
    if (_pyfunc_op_equals(key, "fill")) {
        return _pymeth_upper.call(((ink(doc, _pymeth_get.call(node, key, "#ffffff")))));
    }
    return _pymeth_upper.call(((ink(doc, _pymeth_get.call(node, key, "")))));
};

inspector_read = function flx_inspector_read (doc, scene) {
    var after, arrangement, before, bounds, captions, d, delta, explicit, family, field, g, groups, ids, inside_taper, j, k, keys, length, n, others, p, pads, ref, refs, results, rule, rules, sets, stub78_seq, stub79_itr, stub80_seq, stub81_itr, stub82_seq, stub83_itr, stub84_seq, stub85_itr, stub86_seq, stub87_itr, stub88_seq, stub89_itr, stub90_seq, stub91_itr, stub92_seq, stub93_itr, tag, visible;
    visible = ({});
    results = [];
    bounds = [];
    explicit = [];
    refs = ({});
    captions = [];
    stub78_seq = doc["nodes"];
    if ((typeof stub78_seq === "object") && (!Array.isArray(stub78_seq))) { stub78_seq = Object.keys(stub78_seq);}
    for (stub79_itr = 0; stub79_itr < stub78_seq.length; stub79_itr += 1) {
        d = stub78_seq[stub79_itr];
        if (_pyfunc_truthy(_pymeth_get.call(d, "hidden", false))) {
            continue;
        }
        k = d["id"];
        visible[k] = d;
        g = scene["groups"][k];
        if ((!_pyfunc_truthy(_pymeth_get.call(d, "frameGroup", false)))) {
            bounds = merged(bounds, g["box"]);
        }
        if (_pyfunc_op_equals(d["kind"], "label")) {
            _pymeth_append.call(captions, k);
        }
        family = _pymeth_get.call(d, "styleGroup", "");
        if (_pyfunc_truthy(family)) {
            tag = (d["kind"] + "_") + family;
            if ((!_pyfunc_op_contains(tag, refs))) {
                refs[tag] = [];
            }
            _pymeth_append.call(refs[tag], k);
        }
        if (_pyfunc_op_equals(d["kind"], "link")) {
            pads = _pymeth_get.call(d, "gap", 1.2);
            if ((!Array.isArray(pads))) {
                pads = [pads, pads];
            }
            if ((Math.max(pads[0], pads[1]) > (Math.max(5, (_pyfunc_op_mult(_pymeth_get.call(d, "arrow", 3.4), 1.8)))))) {
                _pymeth_append.call(results, ([k, "gap", "", "", Math.max(pads[0], pads[1])]));
            }
        }
    }
    groups = scene["groups"];
    rules = _pymeth_get.call(doc, "inspection", []);
    sets = [];
    arrangement = _pymeth_get.call(((_pymeth_get.call(doc, "publication", ({})))), "at", 0);
    stub80_seq = rules;
    if ((typeof stub80_seq === "object") && (!Array.isArray(stub80_seq))) { stub80_seq = Object.keys(stub80_seq);}
    for (stub81_itr = 0; stub81_itr < stub80_seq.length; stub81_itr += 1) {
        rule = stub80_seq[stub81_itr];
        if ((_pyfunc_op_equals(_pymeth_get.call(rule, "layout", arrangement), arrangement))) {
            _pymeth_append.call(sets, rule);
        }
    }
    stub82_seq = refs;
    if ((typeof stub82_seq === "object") && (!Array.isArray(stub82_seq))) { stub82_seq = Object.keys(stub82_seq);}
    for (stub83_itr = 0; stub83_itr < stub82_seq.length; stub83_itr += 1) {
        tag = stub82_seq[stub83_itr];
        ids = refs[tag];
        if ((ids.length > 1)) {
            n = visible[ids[0]];
            keys = ["fill", "stroke", "lw", "shadow"];
            if (_pyfunc_op_equals(n["kind"], "label")) {
                keys = ["font", "size", "color", "bold"];
            }
            if (_pyfunc_op_contains(n["kind"], ["path", "link"])) {
                keys = ["stroke", "lw"];
            }
            _pymeth_append.call(sets, ({ids: ids, fields: keys}));
        }
    }
    stub88_seq = sets;
    if ((typeof stub88_seq === "object") && (!Array.isArray(stub88_seq))) { stub88_seq = Object.keys(stub88_seq);}
    for (stub89_itr = 0; stub89_itr < stub88_seq.length; stub89_itr += 1) {
        rule = stub88_seq[stub89_itr];
        ids = rule["ids"];
        if ((ids.length < 2)) {
            continue;
        }
        ref = ids[0];
        if ((!_pyfunc_op_contains(ref, visible))) {
            continue;
        }
        stub86_seq = ids.slice(1);
        if ((typeof stub86_seq === "object") && (!Array.isArray(stub86_seq))) { stub86_seq = Object.keys(stub86_seq);}
        for (stub87_itr = 0; stub87_itr < stub86_seq.length; stub87_itr += 1) {
            k = stub86_seq[stub87_itr];
            if ((!_pyfunc_op_contains(k, visible))) {
                _pymeth_append.call(results, [ref, "absent", k, "", 0]);
                continue;
            }
            d = visible[k];
            stub84_seq = rule["fields"];
            if ((typeof stub84_seq === "object") && (!Array.isArray(stub84_seq))) { stub84_seq = Object.keys(stub84_seq);}
            for (stub85_itr = 0; stub85_itr < stub84_seq.length; stub85_itr += 1) {
                field = stub84_seq[stub85_itr];
                if (_pyfunc_op_contains(field, ["x", "y"])) {
                    _pymeth_append.call(explicit, ((k + ".") + field));
                    delta = (groups[ref][field]) - (groups[k][field]);
                    if ((_pyfunc_abs(delta) > 0.1)) {
                        _pymeth_append.call(results, [k, "align", ref, field, delta]);
                    }
                } else if (_pyfunc_op_contains(field, ["stroke", "fill", "color", "font", "size", "bold", "lw", "shadow"])) {
                    if ((!_pyfunc_op_equals(inspector_value(doc, d, field), inspector_value(doc, visible[ref], field)))) {
                        _pymeth_append.call(results, [k, "style", ref, field, 0]);
                    }
                }
            }
        }
    }
    stub90_seq = captions;
    if ((typeof stub90_seq === "object") && (!Array.isArray(stub90_seq))) { stub90_seq = Object.keys(stub90_seq);}
    for (stub91_itr = 0; stub91_itr < stub90_seq.length; stub91_itr += 1) {
        k = stub90_seq[stub91_itr];
        d = visible[k];
        ref = _pymeth_get.call(d, "parent", "");
        if ((_pyfunc_op_contains(ref, visible) && ((!_pyfunc_op_contains((k + ".x"), explicit))) && ((_pyfunc_op_equals(_pymeth_get.call(d, "align", "middle"), "middle"))) && ((!_pyfunc_truthy(_pymeth_get.call(d, "freeLabel", false)))))) {
            p = visible[ref];
            if ((_pyfunc_op_contains(p["kind"], ["rect", "dot", "encoder", "image", "grid", "vector"]) && ((!_pyfunc_truthy(_pymeth_get.call(p, "frameGroup", false)))))) {
                delta = (groups[ref]["x"]) - (groups[k]["x"]);
                inside_taper = _pyfunc_op_equals(p["kind"], "encoder") && (((_pyfunc_abs(((groups[ref]["y"]) - (groups[k]["y"])))) < _pyfunc_op_mult(p["h"], 0.45)));
                if ((((!_pyfunc_truthy(inside_taper))) && ((((0.28 <= _pyfunc_abs(delta))) && ((_pyfunc_abs(delta) <= (Math.min(3, _pyfunc_op_mult(p["w"], 0.18))))))))) {
                    _pymeth_append.call(results, [k, "near", ref, "x", delta]);
                }
            }
        }
    }
    if ((captions.length > 5)) {
        others = [];
        stub92_seq = captions;
        if ((typeof stub92_seq === "object") && (!Array.isArray(stub92_seq))) { stub92_seq = Object.keys(stub92_seq);}
        for (stub93_itr = 0; stub93_itr < stub92_seq.length; stub93_itr += 1) {
            k = stub92_seq[stub93_itr];
            if ((!_pyfunc_op_equals(_pymeth_get.call(visible[k], "font", doc["font"]), doc["font"]))) {
                _pymeth_append.call(others, k);
            }
        }
        if ((others.length == 1)) {
            _pymeth_append.call(results, ([others[0], "face", "", "font", 0]));
        }
    }
    if ((_pyfunc_truthy(bounds) && (visible.length > 5))) {
        for (j = 0; j < 2; j += 1) {
            length = (_pyfunc_op_equals(j, 0))? (doc["width"]) : (doc["height"]);
            before = bounds[j];
            after = length - bounds[j + 2];
            if ((((Math.max(before, after) > _pyfunc_op_mult(0.13, length))) && (((_pyfunc_abs((before - after))) > _pyfunc_op_mult(0.09, length))))) {
                _pymeth_append.call(results, ["", "margin", "", (_pyfunc_op_equals(j, 0))? ("x") : ("y"), _pyfunc_abs((before - after))]);
            }
        }
    }
    return results;
};

background_level = function flx_background_level (hexcode) {
    var c, digits, j, rgb, stub94_seq, stub95_itr;
    digits = "0123456789ABCDEF";
    rgb = [];
    stub94_seq = [1, 3, 5];
    if ((typeof stub94_seq === "object") && (!Array.isArray(stub94_seq))) { stub94_seq = Object.keys(stub94_seq);}
    for (stub95_itr = 0; stub95_itr < stub94_seq.length; stub95_itr += 1) {
        j = stub94_seq[stub95_itr];
        c = (_pyfunc_op_add((_pyfunc_op_mult((_pymeth_index.call(digits, _pymeth_upper.call(hexcode[j]))), 16)), (_pymeth_index.call(digits, _pymeth_upper.call(hexcode[j + 1]))))) / 255;
        _pymeth_append.call(rgb, (((c <= 0.04045))? (c / 12.92) : (Math.pow(((c + 0.055) / 1.055), 2.4))));
    }
    return _pyfunc_op_add((_pyfunc_op_add(_pyfunc_op_mult(0.2126, rgb[0]), _pyfunc_op_mult(0.7152, rgb[1]))), _pyfunc_op_mult(0.0722, rgb[2]));
};

operator_inputs = function flx_operator_inputs (doc) {
    var children, dest, dst, errors, n, rule, src, stub100_seq, stub101_itr, stub96_seq, stub97_itr, stub98_seq, stub99_itr, visible, wanted;
    children = ({});
    visible = ({});
    stub96_seq = doc["nodes"];
    if ((typeof stub96_seq === "object") && (!Array.isArray(stub96_seq))) { stub96_seq = Object.keys(stub96_seq);}
    for (stub97_itr = 0; stub97_itr < stub96_seq.length; stub97_itr += 1) {
        n = stub96_seq[stub97_itr];
        if (_pyfunc_truthy(_pymeth_get.call(n, "hidden", false))) {
            continue;
        }
        visible[n["id"]] = true;
        if ((_pyfunc_op_equals(n["kind"], "link") && ((_pymeth_get.call(n, "arrow", 3.4) > 0)))) {
            dst = _pymeth_split.call(((_pymeth_split.call(n["b"], ".")[0])), "--")[0];
            src = _pymeth_split.call(((_pymeth_split.call(n["a"], ".")[0])), "--")[0];
            if ((!_pyfunc_op_contains(dst, children))) {
                children[dst] = [];
            }
            if ((!_pyfunc_op_contains(src, children[dst]))) {
                _pymeth_append.call(children[dst], src);
            }
        }
    }
    errors = ({});
    stub100_seq = _pymeth_get.call(((_pymeth_get.call(doc, "manuscript", ({})))), "checks", []);
    if ((typeof stub100_seq === "object") && (!Array.isArray(stub100_seq))) { stub100_seq = Object.keys(stub100_seq);}
    for (stub101_itr = 0; stub101_itr < stub100_seq.length; stub101_itr += 1) {
        rule = stub100_seq[stub101_itr];
        if (_pyfunc_op_contains("inputs", rule)) {
            dest = rule["ids"][0];
            stub98_seq = rule["inputs"];
            if ((typeof stub98_seq === "object") && (!Array.isArray(stub98_seq))) { stub98_seq = Object.keys(stub98_seq);}
            for (stub99_itr = 0; stub99_itr < stub98_seq.length; stub99_itr += 1) {
                wanted = stub98_seq[stub99_itr];
                if (_pyfunc_truthy(((!_pyfunc_op_contains(wanted, _pymeth_get.call(children, dest, [])))) || (!_pyfunc_op_contains(wanted, visible)))) {
                    if ((!_pyfunc_op_contains(dest, errors))) {
                        errors[dest] = [];
                    }
                    if ((!_pyfunc_op_contains(wanted, errors[dest]))) {
                        _pymeth_append.call(errors[dest], wanted);
                    }
                }
            }
        }
    }
    return errors;
};

port_review = function flx_port_review (doc, scene) {
    var component, dx, dy, end, n, nodes, path, port, ref, results, spec, stub102_seq, stub103_itr, stub104_seq, stub105_itr, stub106_seq, stub107_itr;
    results = [];
    nodes = ({});
    stub102_seq = doc["nodes"];
    if ((typeof stub102_seq === "object") && (!Array.isArray(stub102_seq))) { stub102_seq = Object.keys(stub102_seq);}
    for (stub103_itr = 0; stub103_itr < stub102_seq.length; stub103_itr += 1) {
        n = stub102_seq[stub103_itr];
        nodes[n["id"]] = n;
    }
    stub106_seq = doc["nodes"];
    if ((typeof stub106_seq === "object") && (!Array.isArray(stub106_seq))) { stub106_seq = Object.keys(stub106_seq);}
    for (stub107_itr = 0; stub107_itr < stub106_seq.length; stub107_itr += 1) {
        n = stub106_seq[stub107_itr];
        if ((((!_pyfunc_op_equals(n["kind"], "link"))) || _pymeth_get.call(n, "hidden", false))) {
            continue;
        }
        path = scene["groups"][n["id"]]["parts"][0]["pts"];
        if ((path.length < 2)) {
            continue;
        }
        stub104_seq = ["a", "b"];
        if ((typeof stub104_seq === "object") && (!Array.isArray(stub104_seq))) { stub104_seq = Object.keys(stub104_seq);}
        for (stub105_itr = 0; stub105_itr < stub104_seq.length; stub105_itr += 1) {
            end = stub104_seq[stub105_itr];
            port = _pymeth_split.call(n[end], ".");
            ref = _pymeth_split.call(port[0], "--")[0];
            spec = nodes[ref];
            if (_pyfunc_truthy((_pyfunc_truthy(_pymeth_get.call(spec, "frameGroup", false))) || (_pyfunc_truthy(_pymeth_get.call(spec, "backplate", false))) || _pymeth_get.call(spec, "hidden", false))) {
                continue;
            }
            if (_pyfunc_op_equals(end, "a")) {
                dx = (path[1][0]) - (path[0][0]);
                dy = (path[1][1]) - (path[0][1]);
            } else {
                dx = (path[path.length -2][0]) - (path[path.length -1][0]);
                dy = (path[path.length -2][1]) - (path[path.length -1][1]);
            }
            component = 0;
            if (_pyfunc_op_equals(port[1], "w")) {
                component = -dx;
            }
            if (_pyfunc_op_equals(port[1], "e")) {
                component = dx;
            }
            if (_pyfunc_op_equals(port[1], "n")) {
                component = -dy;
            }
            if (_pyfunc_op_equals(port[1], "s")) {
                component = dy;
            }
            if ((component < (-0.35))) {
                _pymeth_append.call(results, ([n["id"], "inward", ref, (end + ".") + port[1], -component]));
            }
        }
    }
    return results;
};

inspect_connections = function flx_inspect_connections (doc, scene) {
    var a, above, arriving, b, bb, below, bg, box, change, cohort, cost, covered, d, direct, fg, fill, g, groups, hint, items, j, k, kind, label, labels, links, matched, n, op, other, p, pair, parent, path, phrase, prev, pts, r, ratio, raw, ref, rhs, rx, ry, seen, shared, socket, solid, source, stub108_seq, stub109_itr, stub110_seq, stub111_itr, stub112_seq, stub113_itr, stub114_seq, stub115_itr, stub116_seq, stub117_itr, stub118_seq, stub119_itr, stub120_seq, stub121_itr, stub122_seq, stub123_itr, stub124_seq, stub125_itr, stub126_seq, stub127_itr, stub128_seq, stub129_itr, stub130_seq, stub131_itr, stub132_seq, stub133_itr, stub134_seq, stub135_itr, stub136_seq, stub137_itr, stub138_seq, stub139_itr, t, target, targets, token, wire, word, words, words_lower, ypos;
    items = port_review(doc, scene);
    solid = [];
    links = [];
    labels = [];
    groups = scene["groups"];
    arriving = ({});
    shared = [];
    stub108_seq = doc["nodes"];
    if ((typeof stub108_seq === "object") && (!Array.isArray(stub108_seq))) { stub108_seq = Object.keys(stub108_seq);}
    for (stub109_itr = 0; stub109_itr < stub108_seq.length; stub109_itr += 1) {
        n = stub108_seq[stub109_itr];
        if (_pyfunc_truthy(_pymeth_get.call(n, "hidden", false))) {
            continue;
        }
        kind = n["kind"];
        if (_pyfunc_op_equals(kind, "link")) {
            _pymeth_append.call(links, n);
            if ((_pymeth_get.call(n, "arrow", 3.4) > 0)) {
                socket = _pymeth_split.call(n["b"], ".")[0];
                if ((!_pyfunc_op_contains(socket, arriving))) {
                    arriving[socket] = [];
                }
                _pymeth_append.call(arriving[socket], n);
            }
        }
        if (_pyfunc_truthy(_pymeth_get.call(n, "sharedJunction", false))) {
            _pymeth_append.call(shared, n["id"]);
        }
        if (_pyfunc_op_equals(kind, "label")) {
            _pymeth_append.call(labels, n);
        }
        if ((_pyfunc_op_contains(kind, ["image", "grid", "encoder", "rect"]) && ((!_pyfunc_truthy(_pymeth_get.call(n, "frameGroup", false)))) && ((!_pyfunc_truthy(_pymeth_get.call(n, "backplate", false)))))) {
            if ((_pyfunc_op_equals(kind, "rect") && ((!_pyfunc_truthy(_pymeth_get.call(n, "fill", "")))))) {
                continue;
            }
            if ((((Math.min(n["w"], n["h"]) < 6)) || (_pyfunc_op_mult(n["w"], n["h"]) > (_pyfunc_op_mult(_pyfunc_op_mult(doc["width"], doc["height"]), 0.2))))) {
                continue;
            }
            g = groups[n["id"]];
            rx = _pyfunc_op_mult(n["w"], 0.5);
            ry = _pyfunc_op_mult(n["h"], ((_pyfunc_op_equals(kind, "encoder"))? (0.29) : (0.5)));
            box = [g["x"] - rx, g["y"] - ry, _pyfunc_op_add(g["x"], rx), _pyfunc_op_add(g["y"], ry)];
            _pymeth_append.call(solid, [n, box]);
        }
    }
    if (((_pyfunc_op_mult(_pyfunc_op_add(solid.length, labels.length), _pyfunc_op_add(links.length, labels.length))) > 350000)) {
        return [["", "large", "", "", 0]];
    }
    stub114_seq = arriving;
    if ((typeof stub114_seq === "object") && (!Array.isArray(stub114_seq))) { stub114_seq = Object.keys(stub114_seq);}
    for (stub115_itr = 0; stub115_itr < stub114_seq.length; stub115_itr += 1) {
        socket = stub114_seq[stub115_itr];
        cohort = arriving[socket];
        if (((cohort.length < 2) || (_pyfunc_op_contains((_pymeth_split.call(socket, "--")[0]), shared)))) {
            continue;
        }
        seen = [];
        stub112_seq = cohort;
        if ((typeof stub112_seq === "object") && (!Array.isArray(stub112_seq))) { stub112_seq = Object.keys(stub112_seq);}
        for (stub113_itr = 0; stub113_itr < stub112_seq.length; stub113_itr += 1) {
            n = stub112_seq[stub113_itr];
            op = _pymeth_get.call(n, "joinOp", "");
            stub110_seq = seen;
            if ((typeof stub110_seq === "object") && (!Array.isArray(stub110_seq))) { stub110_seq = Object.keys(stub110_seq);}
            for (stub111_itr = 0; stub111_itr < stub110_seq.length; stub111_itr += 1) {
                prev = stub110_seq[stub111_itr];
                other = _pymeth_get.call(prev, "joinOp", "");
                if ((_pyfunc_truthy(op) && _pyfunc_truthy(other) && ((!_pyfunc_op_equals(other, op))))) {
                    _pymeth_append.call(items, ([n["id"], "operator", prev["id"], socket, 0]));
                    break;
                }
                if ((((!(_pyfunc_truthy(op) && _pyfunc_truthy(other)))) && (_pyfunc_truthy(_pymeth_get.call(n, "dash", false))) && (_pyfunc_truthy(_pymeth_get.call(prev, "dash", false))) && ((!_pyfunc_op_equals(_pymeth_get.call(n, "stroke", ""), _pymeth_get.call(prev, "stroke", "")))))) {
                    _pymeth_append.call(items, ([n["id"], "converge", prev["id"], socket, 0]));
                    break;
                }
            }
            if ((seen.length < 12)) {
                _pymeth_append.call(seen, n);
            }
        }
    }
    stub118_seq = links;
    if ((typeof stub118_seq === "object") && (!Array.isArray(stub118_seq))) { stub118_seq = Object.keys(stub118_seq);}
    for (stub119_itr = 0; stub119_itr < stub118_seq.length; stub119_itr += 1) {
        n = stub118_seq[stub119_itr];
        k = n["id"];
        pts = groups[k]["parts"][0]["pts"];
        targets = [_pymeth_split.call(((_pymeth_split.call(n["a"], ".")[0])), "--")[0], _pymeth_split.call(((_pymeth_split.call(n["b"], ".")[0])), "--")[0]];
        stub116_seq = solid;
        if ((typeof stub116_seq === "object") && (!Array.isArray(stub116_seq))) { stub116_seq = Object.keys(stub116_seq);}
        for (stub117_itr = 0; stub117_itr < stub116_seq.length; stub117_itr += 1) {
            pair = stub116_seq[stub117_itr];
            d = pair[0];
            t = d["id"];
            if (_pyfunc_op_contains(t, targets)) {
                continue;
            }
            raw = pair[1];
            bb = [raw[0] + 1.25, raw[1] + 1.25, raw[2] - 1.25, raw[3] - 1.25];
            if (_pyfunc_truthy((_pyfunc_truthy(segment_hits_label(pts[0], pts[0], bb))) || segment_hits_label(pts[pts.length -1], pts[pts.length -1], bb))) {
                continue;
            }
            for (j = 1; j < pts.length; j += 1) {
                if (_pyfunc_truthy(segment_hits_label(pts[j - 1], pts[j], bb))) {
                    _pymeth_append.call(items, [k, "through", t, "", 0]);
                    break;
                }
            }
        }
    }
    direct = ({});
    stub120_seq = links;
    if ((typeof stub120_seq === "object") && (!Array.isArray(stub120_seq))) { stub120_seq = Object.keys(stub120_seq);}
    for (stub121_itr = 0; stub121_itr < stub120_seq.length; stub121_itr += 1) {
        n = stub120_seq[stub121_itr];
        if ((_pymeth_get.call(n, "arrow", 3.4) > 0)) {
            target = _pymeth_split.call(((_pymeth_split.call(n["b"], ".")[0])), "--")[0];
            source = _pymeth_split.call(((_pymeth_split.call(n["a"], ".")[0])), "--")[0];
            if ((!_pyfunc_op_contains(target, direct))) {
                direct[target] = [];
            }
            if ((!_pyfunc_op_contains(source, direct[target]))) {
                _pymeth_append.call(direct[target], source);
            }
        }
    }
    stub138_seq = labels;
    if ((typeof stub138_seq === "object") && (!Array.isArray(stub138_seq))) { stub138_seq = Object.keys(stub138_seq);}
    for (stub139_itr = 0; stub139_itr < stub138_seq.length; stub139_itr += 1) {
        n = stub138_seq[stub139_itr];
        k = n["id"];
        ref = _pymeth_get.call(n, "parent", "");
        box = groups[k]["box"];
        words_lower = _pymeth_lower.call(_pymeth_get.call(n, "text", ""));
        if ((((!_pyfunc_truthy(_pymeth_get.call(n, "keepNote", false)))) && (words_lower.length < 65))) {
            change = false;
            stub122_seq = ["relative growth", "rate of change", "growth rate", "relative increase", "if improved", "\u76f8\u5bf9\u53d8\u5316", "\u589e\u957f\u7387", "\u53d8\u5316\u7387"];
            if ((typeof stub122_seq === "object") && (!Array.isArray(stub122_seq))) { stub122_seq = Object.keys(stub122_seq);}
            for (stub123_itr = 0; stub123_itr < stub122_seq.length; stub123_itr += 1) {
                phrase = stub122_seq[stub123_itr];
                if (_pyfunc_op_contains(phrase, words_lower)) {
                    change = true;
                }
            }
            if (_pyfunc_truthy(change)) {
                stub124_seq = ["epoch", "batch", "relative to", "since", "from ", "t-", "t\u2212", "baseline", "\u57fa\u51c6", "\u524d\u4e00", "\u76f8\u90bb", "\u4e0a\u8f6e"];
                if ((typeof stub124_seq === "object") && (!Array.isArray(stub124_seq))) { stub124_seq = Object.keys(stub124_seq);}
                for (stub125_itr = 0; stub125_itr < stub124_seq.length; stub125_itr += 1) {
                    hint = stub124_seq[stub125_itr];
                    if (_pyfunc_op_contains(hint, words_lower)) {
                        change = false;
                    }
                }
                if (_pyfunc_truthy(change)) {
                    _pymeth_append.call(items, [k, "basis", ref, "", 0]);
                }
            }
        }
        if ((_pyfunc_truthy(ref) && ((_pyfunc_op_equals((_pymeth_get.call(direct, ref, []).length), 1))) && ((!_pyfunc_truthy(_pymeth_get.call(n, "symbolic", false)))))) {
            rhs = _pymeth_split.call(_pymeth_get.call(n, "text", ""), "=")[(_pymeth_split.call(_pymeth_get.call(n, "text", ""), "=")).length -1];
            if (((_pyfunc_truthy(_pyfunc_op_contains("\u00b7", rhs) || _pyfunc_op_contains("\u2299", rhs) || _pyfunc_op_contains("\u00d7", rhs) || _pyfunc_op_contains("+", rhs))) && ((_pymeth_count.call(rhs, "*") >= 4)))) {
                matched = ({});
                covered = [];
                stub126_seq = labels;
                if ((typeof stub126_seq === "object") && (!Array.isArray(stub126_seq))) { stub126_seq = Object.keys(stub126_seq);}
                for (stub127_itr = 0; stub127_itr < stub126_seq.length; stub127_itr += 1) {
                    label = stub126_seq[stub127_itr];
                    token = _pymeth_strip.call(_pymeth_get.call(label, "text", ""));
                    parent = _pymeth_get.call(label, "parent", "");
                    if ((_pyfunc_truthy(parent) && ((!_pyfunc_op_equals(parent, ref))) && (token.length == 3) && _pyfunc_op_equals(token[0], "*") && _pyfunc_op_equals(token[2], "*") && _pyfunc_op_contains(token, rhs) && _pyfunc_op_contains(parent, groups))) {
                        if (_pyfunc_op_contains(parent, direct[ref])) {
                            _pymeth_append.call(covered, token);
                        } else {
                            cost = _pyfunc_op_add((_pyfunc_abs(((groups[parent]["y"]) - (groups[ref]["y"])))), (_pyfunc_abs(((groups[parent]["x"]) - (groups[ref]["x"])))));
                            if ((((!_pyfunc_op_contains(token, matched))) || (cost < (matched[token][0])))) {
                                matched[token] = [cost, parent];
                            }
                        }
                    }
                }
                stub128_seq = matched;
                if ((typeof stub128_seq === "object") && (!Array.isArray(stub128_seq))) { stub128_seq = Object.keys(stub128_seq);}
                for (stub129_itr = 0; stub129_itr < stub128_seq.length; stub129_itr += 1) {
                    token = stub128_seq[stub129_itr];
                    if ((!_pyfunc_op_contains(token, covered))) {
                        _pymeth_append.call(items, ([k, "operand", matched[token][1], token[1], 0]));
                        break;
                    }
                }
            }
        }
        words = 0;
        stub130_seq = _pymeth_split.call(_pymeth_get.call(n, "text", ""), " ");
        if ((typeof stub130_seq === "object") && (!Array.isArray(stub130_seq))) { stub130_seq = Object.keys(stub130_seq);}
        for (stub131_itr = 0; stub131_itr < stub130_seq.length; stub131_itr += 1) {
            word = stub130_seq[stub131_itr];
            if (((word.length > 1) && ((_pyfunc_op_contains(_pymeth_lower.call(word[0]), "abcdefghijklmnopqrstuvwxyz"))))) {
                words += 1;
            }
        }
        ypos = groups[k]["y"];
        if (((words >= 5) && ((!_pyfunc_truthy(_pymeth_get.call(n, "bold", false)))) && ((!_pyfunc_truthy(_pymeth_get.call(n, "keepNote", false)))) && (((box[2] - box[0]) > _pyfunc_op_mult(doc["width"], 0.2))) && ((((_pyfunc_op_mult(doc["height"], 0.18) < ypos)) && ((ypos < _pyfunc_op_mult(doc["height"], 0.83))))))) {
            above = false;
            below = false;
            stub132_seq = links;
            if ((typeof stub132_seq === "object") && (!Array.isArray(stub132_seq))) { stub132_seq = Object.keys(stub132_seq);}
            for (stub133_itr = 0; stub133_itr < stub132_seq.length; stub133_itr += 1) {
                wire = stub132_seq[stub133_itr];
                path = groups[wire["id"]]["parts"][0]["pts"];
                for (j = 1; j < path.length; j += 1) {
                    a = path[j - 1];
                    b = path[j];
                    if (((((_pyfunc_abs((a[1] - b[1]))) < 1)) && ((Math.max(a[0], b[0]) >= box[0])) && ((Math.min(a[0], b[0]) <= box[2])))) {
                        if ((((0 < (ypos - a[1]))) && (((ypos - a[1]) < _pyfunc_op_mult(doc["height"], 0.23))))) {
                            above = true;
                        }
                        if ((((0 < (a[1] - ypos))) && (((a[1] - ypos) < _pyfunc_op_mult(doc["height"], 0.23))))) {
                            below = true;
                        }
                    }
                }
                if ((_pyfunc_truthy(above) && _pyfunc_truthy(below))) {
                    _pymeth_append.call(items, [k, "corridor", "", "", words]);
                    break;
                }
            }
        }
        if ((!_pyfunc_truthy(ref))) {
            continue;
        }
        stub136_seq = solid;
        if ((typeof stub136_seq === "object") && (!Array.isArray(stub136_seq))) { stub136_seq = Object.keys(stub136_seq);}
        for (stub137_itr = 0; stub137_itr < stub136_seq.length; stub137_itr += 1) {
            pair = stub136_seq[stub137_itr];
            r = pair[0];
            if ((((!_pyfunc_op_equals(ref, r["id"]))) || (!_pyfunc_op_contains(r["kind"], ["rect", "encoder"])))) {
                continue;
            }
            b = pair[1];
            if (((b[0] <= box[0]) && (b[1] <= box[1]) && (b[2] >= box[2]) && (b[3] >= box[3]))) {
                fill = _pymeth_get.call(((_pymeth_get.call(((_pymeth_get.call(r, "parts", ({})))), "body", ({})))), "fill", _pymeth_get.call(r, "fill", ""));
                if (_pyfunc_truthy(fill)) {
                    bg = background_level(ink(doc, fill));
                    stub134_seq = groups[k]["parts"];
                    if ((typeof stub134_seq === "object") && (!Array.isArray(stub134_seq))) { stub134_seq = Object.keys(stub134_seq);}
                    for (stub135_itr = 0; stub135_itr < stub134_seq.length; stub135_itr += 1) {
                        p = stub134_seq[stub135_itr];
                        if (_pyfunc_truthy(_pymeth_get.call(p, "color", ""))) {
                            fg = background_level(p["color"]);
                            ratio = (Math.max(bg, fg) + 0.05) / (Math.min(bg, fg) + 0.05);
                            if ((ratio < 2.8)) {
                                _pymeth_append.call(items, [k, "contrast", ref, "", ratio]);
                                break;
                            }
                        }
                    }
                }
            }
        }
    }
    return items;
};

reading_box = function flx_reading_box (scene, name) {
    var group, parts;
    parts = _pymeth_split.call(name, "--");
    group = _pymeth_get.call(scene["groups"], parts[0]);
    if ((((!_pyfunc_truthy(group))) || (parts.length > 2))) {
        return [];
    }
    if ((parts.length == 2)) {
        return _pymeth_get.call(group["partbox"], parts[1], []);
    }
    return group["box"];
};

witness_fill = function flx_witness_fill (scene, name) {
    var group, ids, key, p, stub140_seq, stub141_itr;
    ids = _pymeth_split.call(name, "--");
    group = _pymeth_get.call(scene["groups"], ids[0]);
    if ((((!_pyfunc_truthy(group))) || (ids.length > 2))) {
        return "";
    }
    key = ((ids.length > 1))? (ids[1]) : ("body");
    if ((_pyfunc_op_equals(key, "frame") || _pyfunc_op_equals(key, "shadow"))) {
        return "";
    }
    stub140_seq = group["parts"];
    if ((typeof stub140_seq === "object") && (!Array.isArray(stub140_seq))) { stub140_seq = Object.keys(stub140_seq);}
    for (stub141_itr = 0; stub141_itr < stub140_seq.length; stub141_itr += 1) {
        p = stub140_seq[stub141_itr];
        if ((((_pyfunc_op_equals(_pymeth_get.call(p, "part"), key))) && ((_pyfunc_op_contains(_pymeth_get.call(p, "kind"), ["dot", "rect", "path"]))))) {
            return _pymeth_upper.call(_pymeth_get.call(p, "fill", ""));
        }
    }
    return "";
};

reading_review = function flx_reading_review (doc, scene, reading) {
    var box, color, complete, cue, dim, dist, dx, dy, first, hidden, key, last, marks, mid, n, notes, path, pos, prev, pt, question, span, stub142_seq, stub143_itr, stub144_seq, stub145_itr, stub146_seq, stub147_itr, stub148_seq, stub149_itr, stub150_seq, stub151_itr, stub152_seq, stub153_itr, stub154_seq, stub155_itr, targets, title;
    notes = [];
    hidden = ({});
    stub142_seq = doc["nodes"];
    if ((typeof stub142_seq === "object") && (!Array.isArray(stub142_seq))) { stub142_seq = Object.keys(stub142_seq);}
    for (stub143_itr = 0; stub143_itr < stub142_seq.length; stub143_itr += 1) {
        n = stub142_seq[stub143_itr];
        if (_pyfunc_truthy(_pymeth_get.call(n, "hidden"))) {
            hidden[n["id"]] = true;
        }
    }
    stub154_seq = reading;
    if ((typeof stub154_seq === "object") && (!Array.isArray(stub154_seq))) { stub154_seq = Object.keys(stub154_seq);}
    for (stub155_itr = 0; stub155_itr < stub154_seq.length; stub155_itr += 1) {
        cue = stub154_seq[stub155_itr];
        path = _pymeth_get.call(cue, "path", []);
        marks = _pymeth_get.call(cue, "mark", []);
        targets = _pymeth_get.call(cue, "covers", []);
        title = cue["name"];
        complete = true;
        question = _pymeth_get.call(cue, "test", ({}));
        stub144_seq = _pyfunc_op_add((_pyfunc_op_add((_pyfunc_op_add(_pyfunc_op_add(path, marks), targets)), _pymeth_get.call(question, "show", []))), _pymeth_get.call(question, "compare", []));
        if ((typeof stub144_seq === "object") && (!Array.isArray(stub144_seq))) { stub144_seq = Object.keys(stub144_seq);}
        for (stub145_itr = 0; stub145_itr < stub144_seq.length; stub145_itr += 1) {
            key = stub144_seq[stub145_itr];
            if (_pyfunc_truthy(((_pyfunc_op_contains((_pymeth_split.call(key, "--")[0]), hidden))) || (!_pyfunc_truthy(reading_box(scene, key))))) {
                _pymeth_append.call(notes, [title, "missing", key]);
                complete = false;
            }
        }
        if ((!_pyfunc_truthy(complete))) {
            continue;
        }
        first = "";
        stub146_seq = _pymeth_get.call(cue, "sameMark", []);
        if ((typeof stub146_seq === "object") && (!Array.isArray(stub146_seq))) { stub146_seq = Object.keys(stub146_seq);}
        for (stub147_itr = 0; stub147_itr < stub146_seq.length; stub147_itr += 1) {
            mid = stub146_seq[stub147_itr];
            color = witness_fill(scene, mid);
            if ((!_pyfunc_truthy(color))) {
                _pymeth_append.call(notes, [title, "noFill", mid]);
            } else if ((_pyfunc_truthy(first) && ((!_pyfunc_op_equals(color, first))))) {
                _pymeth_append.call(notes, [title, "differentInk", mid]);
            } else if ((!_pyfunc_truthy(first))) {
                first = color;
            }
        }
        if (_pyfunc_truthy(marks)) {
            span = [];
            stub148_seq = marks;
            if ((typeof stub148_seq === "object") && (!Array.isArray(stub148_seq))) { stub148_seq = Object.keys(stub148_seq);}
            for (stub149_itr = 0; stub149_itr < stub148_seq.length; stub149_itr += 1) {
                key = stub148_seq[stub149_itr];
                span = merged(span, reading_box(scene, key));
            }
            dim = (((span[2] - span[0]) >= (span[3] - span[1])))? (0) : (1);
            stub150_seq = targets;
            if ((typeof stub150_seq === "object") && (!Array.isArray(stub150_seq))) { stub150_seq = Object.keys(stub150_seq);}
            for (stub151_itr = 0; stub151_itr < stub150_seq.length; stub151_itr += 1) {
                key = stub150_seq[stub151_itr];
                box = reading_box(scene, key);
                pos = _pyfunc_op_mult(_pyfunc_op_add(box[dim], box[dim + 2]), 0.5);
                if ((((pos < (span[dim] - 2))) || (pos > (span[dim + 2] + 2)))) {
                    _pymeth_append.call(notes, [title, "span", key]);
                } else if (((((Math.min((_pyfunc_abs((box[1 - dim] - span[3 - dim]))), (_pyfunc_abs((span[1 - dim] - box[3 - dim]))))) > (Math.max(18, (_pyfunc_op_mult((box[3 - dim] - box[1 - dim]), 0.48)))))) && (((box[1 - dim] > span[3 - dim]) || (span[1 - dim] > box[3 - dim]))))) {
                    _pymeth_append.call(notes, [title, "far", key]);
                }
            }
        }
        last = [];
        prev = "";
        stub152_seq = path;
        if ((typeof stub152_seq === "object") && (!Array.isArray(stub152_seq))) { stub152_seq = Object.keys(stub152_seq);}
        for (stub153_itr = 0; stub153_itr < stub152_seq.length; stub153_itr += 1) {
            key = stub152_seq[stub153_itr];
            box = reading_box(scene, key);
            pt = [_pyfunc_op_mult(_pyfunc_op_add(box[0], box[2]), 0.5), _pyfunc_op_mult(_pyfunc_op_add(box[1], box[3]), 0.5)];
            if (_pyfunc_truthy(last)) {
                dx = pt[0] - last[0];
                dy = pt[1] - last[1];
                dist = Math.pow((_pyfunc_op_add(_pyfunc_op_mult(dx, dx), _pyfunc_op_mult(dy, dy))), 0.5);
                if ((dist > (_pyfunc_op_mult(Math.max(doc["width"], doc["height"]), 0.55)))) {
                    _pymeth_append.call(notes, [title, "jump", (prev + " \u2192 ") + key]);
                }
                if (((_pyfunc_truthy(_pymeth_get.call(cue, "forward", false))) && ((Math.max(dx, dy) < (_pyfunc_op_mult((Math.max(_pyfunc_abs(dx), _pyfunc_abs(dy))), 0.4)))) && (dist > 14))) {
                    _pymeth_append.call(notes, [title, "back", (prev + " \u2192 ") + key]);
                }
            }
            last = pt;
            prev = key;
        }
    }
    return notes;
};

