import flash.display.CapsStyle;
import flash.display.GradientType;
import flash.display.Graphics;
import flash.display.JointStyle;
import flash.display.LineScaleMode;
import flash.display.Shape;
import flash.display.Sprite;
import flash.display.StageAlign;
import flash.display.StageScaleMode;
import flash.events.Event;
import flash.external.ExternalInterface;
import flash.filters.BitmapFilter;
import flash.filters.DropShadowFilter;
import flash.geom.Matrix;
import flash.text.Font;
import flash.text.TextField;
import flash.text.TextFieldAutoSize;
import flash.text.TextFormat;

// Exactly _FONT_RANGES in src/report.py. Inter lacks U+0149.
@:font("Inter-SemiBold.ttf", "\u0020-\u007e\u00a0-\u0148\u014a-\u017f\u0400-\u045f\u2013-\u2014\u2018-\u2019\u201c-\u201d\u2026\u20ac") class InterFont extends Font {}

// The sizes come with the data, and the film reports only from click() and for errors: during the
// first setData the client has no handler for ExternalInterface yet.
@:keep class Card extends Sprite {
	// INK, MUTED, FAINT, GOLD, GREEN and RED: first modern, then classic.
	static var THEMES = [
		[0xf0f6fc, 0xa6b3c1, 0x75828f, 0xfaca4b, 0x54dd7d, 0xff645f],
		[0xe9e2bf, 0xa6a28f, 0x7d7b6d, 0xffc363, 0x8cd43c, 0xe8412c]
	];
	var classic = false;
	var INK:Int;
	var MUTED:Int;
	var FAINT:Int;
	var GOLD:Int;
	var GREEN:Int;
	var RED:Int;
	static inline var WHITE = 0xffffff;
	static inline var DARK = 0x151411;
	static inline var LABEL = .99;
	static inline var WIDTH = 340;
	// _HANDLE in src/report.py.
	static inline var HANDLE = 34;
	static inline var SLIDE = 260;
	// The order of "heights" from src/report.py.
	static inline var VALUES = 0;
	static inline var OPTIONS = 1;
	static inline var HELP = 2;

	var content = new Sprite();
	var font:String;
	// For "classic": fonts from the client's gfxfontlib.swf, imported by swf.py. Ruffle has no such library.
	var clientFonts = false;
	static var fontlib:Null<Bool> = null;
	var layer = new Sprite();
	var data:Dynamic;
	var open = false;
	var page = VALUES;
	var ready = false;
	var asking = false;
	var card:Sprite;
	var folded:Sprite;
	var back:Shape;
	var clip:Shape;
	var arrow:Shape;
	var sliding = false;
	// Width, height and how much of the card shows: 0 the strip, 1 the card.
	var from = [0.0, 0.0, 0.0];
	var to = [0.0, 0.0, 0.0];
	var since:Float = -SLIDE;

	public function new() {
		super();
		Font.registerFont(InterFont);
		font = new InterFont().fontName;
		addChild(content);
		addEventListener(Event.ENTER_FRAME, frame);
	}

	public function setData(json:String):Void {
		var jump = true;
		try {
			src = json;
			at = 0;
			var d:Dynamic = next();
			if (stage != null) {
				stage.scaleMode = StageScaleMode.NO_SCALE;
				stage.align = StageAlign.TOP_LEFT;
			}
			// Other news must not cut off a running move.
			jump = data == null || d.open != open || !sliding;
			open = d.open;
			data = d;
		} catch (e:flash.errors.Error) {
			fail("data", e);
			return;
		}
		draw();
		// Only for data of the mod: a setting chosen here changes the width before the mod answers.
		if (ready && Math.abs(wide() - data.strip) > .5)
			report("incognito.error", "the strip is " + wide() + " px wide, the mod says " + data.strip);
		aim(jump);
	}

	function draw() {
		var d = data;
		var step = "data";
		try {
			ready = false;
			while (content.numChildren > 0)
				content.removeChildAt(0);
			classic = d.theme == "classic";
			clientFonts = classic && client();
			var colours = THEMES[classic ? 1 : 0];
			INK = colours[0];
			MUTED = colours[1];
			FAINT = colours[2];
			GOLD = colours[3];
			GREEN = colours[4];
			RED = colours[5];
			content.scaleX = content.scaleY = d.scale;
			var clear:Float = d.transparency;
			content.alpha = 1 - clear / 100;
			var heights:Array<Dynamic> = d.heights;
			var pages = [];
			for (p in 0...3) {
				step = "page " + p;
				layer = new Sprite();
				var drawn = (p == OPTIONS ? options(d) : p == HELP ? help(d) : groups(d)) + HANDLE;
				if (Math.abs(drawn - heights[p]) > .5)
					report("incognito.error", "page " + p + " is " + drawn + " px high, the mod says " + heights[p]);
				pages.push(layer);
			}
			step = "card";
			card = new Sprite();
			content.addChild(card);
			back = new Shape();
			back.filters = shadows();
			card.addChild(back);
			layer = new Sprite();
			card.addChild(layer);
			head(d);
			layer.addChild(pages[page]);
			clip = new Shape();
			card.addChild(clip);
			layer.mask = clip;
			arrow = new Shape();
			chevron(arrow.graphics, 0, 0, true);
			card.addChild(arrow);
			step = "strip";
			folded = new Sprite();
			content.addChild(folded);
			layer = folded;
			strip(d);
			ready = true;
			fold();
		} catch (e:flash.errors.Error) {
			ready = false;
			fail(step, e);
		}
	}

	function now():Array<Float> {
		var t = Math.min((flash.Lib.getTimer() - since) / SLIDE, 1);
		var e = 1 - Math.pow(1 - t, 3);
		return [for (i in 0...3) from[i] + (to[i] - from[i]) * e];
	}

	function aim(jump:Bool) {
		if (!ready)
			return;
		var heights:Array<Dynamic> = data.heights;
		var goal:Array<Float> = open ? [WIDTH, heights[page], 1.0] : [wide(), 70.0, 0.0];
		from = jump ? goal : now();
		to = goal;
		since = flash.Lib.getTimer();
		sliding = !jump;
		fold();
	}

	function fold() {
		var c = now();
		var w = c[0], h = c[1], share = c[2];
		back.graphics.clear();
		background(back.graphics, 0, 0, w, h, GOLD);
		button(back.graphics, w / 2 - 24, h - 23, 48, 13);
		clip.graphics.clear();
		clip.graphics.beginFill(0);
		clip.graphics.drawRect(0, 0, w, Math.max(h - HANDLE + 10, 0));
		clip.graphics.endFill();
		arrow.x = w / 2;
		arrow.y = h - 16.5;
		card.alpha = share;
		card.visible = share > 0;
		folded.alpha = 1 - share;
		folded.visible = share < 1;
	}

	function frame(_:Event) {
		if (sliding && ready) {
			// Checked first, so the last frame draws the end state.
			sliding = flash.Lib.getTimer() - since < SLIDE;
			fold();
		}
	}

	function fail(step:String, e:flash.errors.Error) {
		// Typed catches: Haxe turns a Dynamic catch into haxe.Exception, which fails in Ruffle.
		report("incognito.error", step + ", part " + layer.numChildren + ": " + e);
	}

	function report(name:String, ?a:Dynamic, ?b:Dynamic) {
		try {
			ExternalInterface.call(name, a, b);
		} catch (_:flash.errors.Error) {}
	}

	// The client draws a film from the screen's top left corner wherever its component is.
	public function moveTo(x:Float, y:Float):Void {
		content.x = x;
		content.y = y;
	}

	// The places are those of the buttons in strip(), head(), groups() and options(), with 4 px
	// around the buttons.
	public function click(x:Float, y:Float):Void {
		if (!ready)
			return;
		var d = data;
		var heights:Array<Dynamic> = d.heights;
		var buttons:Float = wide() - 89;
		// A question about the reset holds for this one click.
		var asked = asking;
		asking = false;
		if (!open)
			view(true, d.displayMode == "expanded" && y >= 20 && y < 50 && x >= buttons + 25 ? (x >= buttons + 52 ? OPTIONS : HELP) : VALUES);
		else if (y >= 12 && y < 43 && x >= 268) {
			var wanted = x >= 297 ? OPTIONS : HELP;
			view(true, page == wanted ? VALUES : wanted);
		} else if (y >= heights[page] - 30)
			view(false, VALUES);
		else if (page == VALUES) {
			var rows:Array<Dynamic> = d.groups;
			var i = Std.int((y - 70) / 50);
			if (x >= 16 && x < 324 && y >= 70 && i < rows.length && y < 114 + 50 * i) {
				var row:Array<Dynamic> = rows[i];
				row[3] = !row[3];
				draw();
				report("incognito.set", row[0], row[3]);
			}
		} else if (page == OPTIONS && y >= 68 && y < 96 && x >= 30 && x < 310) {
			var steps:Array<Dynamic> = d.steps;
			choose("transparency", 10 * Std.int((x - 30) * steps.length / 280));
		} else if (page == OPTIONS && y >= 118 && y < 150 && x >= 30 && x < 310)
			choose("theme", x < 170 ? "modern" : "classic");
		else if (page == OPTIONS && y >= 168 && y < 200 && x >= 30 && x < 310)
			choose("displayMode", x < 170 ? "compact" : "expanded");
		else if (page == OPTIONS && y >= 210 && y < 242 && asked) {
			// The mod answers with the defaults.
			if (x >= 204 && x < 258)
				report("incognito.set", "reset", true);
		} else if (page == OPTIONS && y >= 210 && y < 242 && x >= 70 && x < 270)
			asking = true;
		if (asked || asking)
			draw();
	}

	function view(state:Bool, shown:Int) {
		open = state;
		page = shown;
		draw();
		aim(false);
		report("incognito.view", open, page);
	}

	function choose(name:String, value:Dynamic) {
		if (untyped data[name] == value)
			return;
		untyped data[name] = value;
		draw();
		report("incognito.set", name, value);
	}

	// Scaleform has no JSON class (Error #1065), and Haxe's reader fails there (Error #1014).
	// shortcut: compact ASCII JSON, as runtime.py writes it; other JSON needs a full reader.
	var src:String;
	var at:Int;

	function next():Dynamic {
		var c = src.charAt(at);
		if (c == "{" || c == "[") {
			var list = c == "[", end = c == "[" ? "]" : "}";
			var value:Dynamic = list ? [] : {};
			at++;
			while (at < src.length && src.charAt(at) != end) {
				if (list)
					value.push(next());
				else {
					var key:String = next();
					at++; // ':'
					untyped value[key] = next();
				}
				// Anything else stops the loop: a broken text must not hang the client.
				if (src.charAt(at) != ",")
					break;
				at++;
			}
			at++;
			return value;
		}
		if (c == '"') {
			var text = "";
			at++;
			while (at < src.length && (c = src.charAt(at++)) != '"') {
				if (c == "\\") {
					c = src.charAt(at++);
					if (c == "u") {
						c = untyped __global__["String"].fromCharCode(__global__["parseInt"](src.substr(at, 4), 16));
						at += 4;
					} else
						c = c == "n" ? "\n" : c == "r" ? "\r" : c == "t" ? "\t" : c == "b" ? "\x08" : c == "f" ? "\x0c" : c;
				}
				text += c;
			}
			return text;
		}
		var start = at;
		while (at < src.length && ",]}".indexOf(src.charAt(at)) < 0)
			at++;
		var word = src.substring(start, at);
		return word == "true" ? true : word == "false" ? false : word == "null" ? null : untyped __global__["parseFloat"](word);
	}

	// _layout in src/report.py counts on these widths, click() on the buttons at the right end.
	function wide():Float {
		var warn:Array<Dynamic> = data.warn;
		return data.displayMode == "compact" ? 64 : warn.length > 0 ? 300 : 238;
	}

	function strip(d:Dynamic) {
		var g = shape(shadows());
		g.beginFill(classic ? 0x6b685a : 0x8a8f96);
		hexagon(g, 0);
		g.endFill();
		var m = new Matrix();
		m.createGradientBox(62, 70, Math.PI / 2, 0, 0);
		g.beginGradientFill(GradientType.LINEAR, classic ? [0x2a2923, DARK] : [0x1c2531, 0x0b121a], [1, 1], [0, 255], m);
		hexagon(g, 2);
		g.endFill();
		var active:Float = d.active;
		eye(31, 35, GOLD, active > 0);
		var badge:Array<Dynamic> = d.badge;
		if (badge != null) {
			var tone:String = badge[1];
			var colour = tone == "green" ? GREEN : tone == "red" ? RED : GOLD;
			box(46, 1, 18, 18, 9, colour, 1);
			if (badge[0] == "")
				check(55, 10, DARK);
			else
				text(badge[0], 12, tone == "red" ? WHITE : DARK, 55, 14.5, .5);
		}
		if (d.displayMode == "compact")
			return;
		var tag = shape(shadows());
		var warn:Array<Dynamic> = d.warn;
		var width = wide(), buttons = width - 89;
		if (warn.length > 0) {
			warning(80, 19, 16);
			label(d.short, 102, 31, RED, 0, buttons - 113);
			text(d.count, 14, INK, 80, 51);
		} else {
			label(d.activeLabel, 80, 30);
			text(d.count, 18, INK, 80, 52);
		}
		box(buttons - 11, 20, 1, 30, 0, WHITE, .12);
		var b = shape();
		for (i in 0...3)
			button(b, buttons + 27 * i, 23.5, 23, 23);
		chevron(shape(), buttons + 11.5, 35, false);
		text("i", 15, INK, buttons + 38.5, 40.5, .5);
		gear(buttons + 65.5, 35, INK);
		background(tag, 68, 10, width - 68, 50, GOLD);
	}

	// As high as _STRIP in src/runtime.py.
	function hexagon(g:Graphics, inset:Float) {
		var w = 31 - inset, h = 35 - inset, s = 17.5 - inset / 2;
		g.moveTo(31, 35 - h);
		g.lineTo(31 + w, 35 - s);
		g.lineTo(31 + w, 35 + s);
		g.lineTo(31, 35 + h);
		g.lineTo(31 - w, 35 + s);
		g.lineTo(31 - w, 35 - s);
		g.lineTo(31, 35 - h);
	}

	function eye(x:Float, y:Float, colour:Int, crossed:Bool) {
		var g = shape();
		g.lineStyle(2, colour, 1, false, LineScaleMode.NORMAL, CapsStyle.ROUND, JointStyle.ROUND);
		g.moveTo(x - 12, y);
		g.curveTo(x, y - 11, x + 12, y);
		g.curveTo(x, y + 11, x - 12, y);
		g.drawCircle(x, y, 3.5);
		if (crossed) {
			// A gap in the colour of the hexagon sets the stroke apart from the eye.
			g.lineStyle(5, classic ? 0x201f1a : 0x131b25, 1, false, LineScaleMode.NORMAL, CapsStyle.ROUND);
			g.moveTo(x - 8, y + 10);
			g.lineTo(x + 8, y - 10);
			g.lineStyle(2, colour, 1, false, LineScaleMode.NORMAL, CapsStyle.ROUND);
			g.moveTo(x - 8, y + 10);
			g.lineTo(x + 8, y - 10);
		}
	}

	function head(d:Dynamic) {
		var b = shape();
		button(b, 272, 16, 23, 23, page == HELP);
		button(b, 301, 16, 23, 23, page == OPTIONS);
		text("i", 15, page == HELP ? GOLD : INK, 283.5, 33, .5);
		gear(312.5, 27.5, page == OPTIONS ? GOLD : INK);
		var left = pill(d.pill, 264, 17, 21, 8, 31.5, MUTED, WHITE, .06, .12);
		text(d.title, 20, INK, 16, 35, 0, 0, left - 10 - 16);
	}

	// A row per group: key, name, detail, hidden, failed.
	function groups(d:Dynamic):Float {
		label(d.hideLabel, 16, 62);
		var rows:Array<Dynamic> = d.groups;
		for (i in 0...rows.length) {
			var row:Array<Dynamic> = rows[i], top = 70 + 50 * i;
			var bad:Bool = row[4];
			box(16, top, 308, 44, 8, WHITE, .045, .07);
			if (bad)
				warning(26, top + 14, 18);
			else
				checkbox(26, top + 13, row[3]);
			label(row[1], 54, top + 19, bad ? RED : INK);
			text(row[2], 12, bad ? RED : FAINT, 54, top + 35, 0, 0, 260);
		}
		var y:Float = 72 + 50 * rows.length;
		var warn:Array<Dynamic> = d.warn;
		if (warn.length > 0) {
			var h = 26 + 16 * warn.length;
			box(16, y, 308, h, 8, RED, .12, .35, RED);
			label(d.warnTitle, 26, y + 18, RED);
			for (k in 0...warn.length)
				text(warn[k], 12, INK, 26, y + 18 + 16 * (k + 1));
			y += h + 12;
		}
		return note(d.note, y);
	}

	function checkbox(x:Float, y:Float, on:Bool) {
		if (on) {
			box(x, y, 18, 18, 5, GOLD, 1);
			check(x + 9, y + 9, DARK);
		} else
			box(x, y, 18, 18, 5, WHITE, .1, .32);
	}

	function note(lines:Array<Dynamic>, y:Float):Float {
		for (k in 0...lines.length)
			text(lines[k], 12, FAINT, 16, y + 12 + 16 * k);
		return y + 16 * lines.length;
	}

	function options(d:Dynamic):Float {
		box(16, 50, 308, 206, 8, WHITE, .045, .07);
		var steps:Array<Dynamic> = d.steps, clear:Float = d.transparency;
		var step = Std.int(Math.min(Math.round(clear / 10), steps.length - 1));
		label(d.clearLabel, 30, 72);
		label(steps[step], 310, 72, INK, 1);
		var pitch = 280 / steps.length;
		for (i in 0...steps.length)
			box(30 + pitch * i, 80, pitch - 4, 10, 5, i <= step ? GOLD : WHITE, i <= step ? 1 : .1);
		pair(d.designLabel, d.themes, 112, classic);
		pair(d.viewLabel, d.views, 162, d.displayMode == "expanded");
		if (asking) {
			label(d.resetAsk, 30, 230.5, GOLD, 0, 168);
			var b = shape();
			button(b, 206, 212, 50, 28);
			button(b, 260, 212, 50, 28);
			label(d.yes, 231, 230.5, RED, .5);
			label(d.no, 285, 230.5, INK, .5);
		} else {
			button(shape(), 70, 212, 200, 28);
			label(d.reset, 170, 230.5, INK, .5);
		}
		return 256;
	}

	function pair(name:String, names:Array<Dynamic>, y:Float, second:Bool) {
		label(name, 30, y);
		for (i in 0...2) {
			var on = (i == 1) == second;
			button(shape(), 30 + 144 * i, y + 8, 136, 28, on);
			label(names[i], 98 + 144 * i, y + 26.5, on ? GOLD : INK, .5);
		}
	}

	function help(d:Dynamic):Float {
		var g = shape();
		var blocks:Array<Dynamic> = d.help;
		var y = 74.0, bottom = 50.0;
		for (block in blocks) {
			var lines:Array<Dynamic> = block;
			label(lines[0], 30, y, GOLD);
			for (i in 1...lines.length)
				text(lines[i], 12.5, INK, 30, y + 3 + 17 * i, 0, 0, 280);
			bottom = y + 3 + 17 * (lines.length - 1) + 12;
			y += 17 * lines.length + 14;
		}
		g.beginFill(WHITE, .045);
		var e = classic ? 0 : 16;
		g.drawRoundRect(16, 50, 308, bottom - 50, e, e);
		g.endFill();
		return bottom;
	}

	function warning(x:Float, y:Float, size:Float) {
		var g = shape();
		var h = size * .9, c = x + size / 2;
		g.beginFill(GOLD);
		g.moveTo(c, y);
		g.lineTo(x + size, y + h);
		g.lineTo(x, y + h);
		g.endFill();
		g.beginFill(DARK);
		g.drawRect(c - 1, y + h * .3, 2, h * .38);
		g.drawRect(c - 1, y + h * .76, 2, 2);
		g.endFill();
	}

	function chevron(g:Graphics, x:Float, y:Float, up:Bool) {
		var s = up ? -1 : 1;
		g.lineStyle(1.5, INK, 1, false, LineScaleMode.NORMAL, CapsStyle.ROUND, JointStyle.ROUND);
		g.moveTo(x - 5, y - 2.5 * s);
		g.lineTo(x, y + 2.5 * s);
		g.lineTo(x + 5, y - 2.5 * s);
	}

	function check(x:Float, y:Float, colour:Int) {
		var g = shape();
		g.lineStyle(2, colour, 1, false, LineScaleMode.NORMAL, CapsStyle.SQUARE, JointStyle.MITER);
		g.moveTo(x - 2.83, y + 1.41);
		g.lineTo(x - 1.41, y + 2.83);
		g.lineTo(x + 2.83, y - 1.41);
	}

	function gear(x:Float, y:Float, colour:Int) {
		var g = shape();
		g.lineStyle(2.2, colour);
		g.drawCircle(x, y, 4);
		g.lineStyle(2.6, colour, 1, false, LineScaleMode.NORMAL, CapsStyle.NONE);
		for (i in 0...8) {
			var c = Math.cos(Math.PI / 4 * i), s = Math.sin(Math.PI / 4 * i);
			g.moveTo(x + 4.8 * c, y + 4.8 * s);
			g.lineTo(x + 7.2 * c, y + 7.2 * s);
		}
	}

	static function shadows():Array<BitmapFilter> {
		return [
			new DropShadowFilter(16, 90, 0, .5, 30, 30, 1, 2),
			new DropShadowFilter(2, 90, 0, .25, 8, 8, 1, 2)
		];
	}

	function background(g:Graphics, x:Float, y:Float, width:Float, height:Float, accent:Int) {
		var m = new Matrix();
		if (classic) {
			g.beginFill(0x4d4b41);
			g.drawRect(x, y, width, height);
			g.endFill();
			m.createGradientBox(width - 2, height - 2, Math.PI / 2, x + 1, y + 1);
			g.beginGradientFill(GradientType.LINEAR, [0x2a2923, DARK], [1, 1], [0, 255], m);
			g.drawRect(x + 1, y + 1, width - 2, height - 2);
			g.endFill();
			g.beginFill(accent);
			g.drawRect(x + 1, y + 1, width - 2, 2);
			g.endFill();
			return;
		}
		var r = Math.min(32, height);
		m.createGradientBox(width, height, Math.PI / 3, x, y);
		g.beginGradientFill(GradientType.LINEAR, [accent, WHITE, WHITE, WHITE], [.75, .07, .04, .14], [0, 97, 179, 255], m);
		g.drawRoundRect(x, y, width, height, r, r);
		g.endFill();
		m.createGradientBox(width - 2, height - 2, Math.PI / 2, x + 1, y + 1);
		g.beginGradientFill(GradientType.LINEAR, [0x141b24, 0x080e16], [1, 1], [0, 255], m);
		g.drawRoundRect(x + 1, y + 1, width - 2, height - 2, r - 2, r - 2);
		g.endFill();
		var rx = .9 * (width - 2), ry = .6 * (height - 2);
		m.createGradientBox(2 * rx, 2 * ry, 0, x + 1 - rx, y + 1 - ry);
		g.beginGradientFill(GradientType.RADIAL, [accent, accent], [.24, 0], [0, 178], m);
		g.drawRoundRect(x + 1, y + 1, width - 2, height - 2, r - 2, r - 2);
		g.endFill();
	}

	function shape(?filters:Array<BitmapFilter>):Graphics {
		var s = new Shape();
		if (filters != null)
			s.filters = filters;
		layer.addChild(s);
		return s.graphics;
	}

	function box(x:Float, y:Float, w:Float, h:Float, radius:Float, colour:Int, alpha:Float, lineAlpha:Float = 0, line:Int = WHITE) {
		var g = shape();
		var e = classic ? 0 : 2 * radius;
		g.beginFill(colour, alpha);
		g.drawRoundRect(x, y, w, h, e, e);
		g.endFill();
		if (lineAlpha > 0) {
			g.lineStyle(1, line, lineAlpha);
			g.drawRoundRect(x + .5, y + .5, w - 1, h - 1, Math.max(e - 1, 0), Math.max(e - 1, 0));
		}
	}

	function button(g:Graphics, x:Float, y:Float, w:Float, h:Float, on:Bool = false) {
		var colour = on ? GOLD : WHITE, e = classic ? 0 : h;
		var m = new Matrix();
		m.createGradientBox(w, h, Math.PI / 2, x, y);
		g.beginGradientFill(GradientType.LINEAR, [colour, colour], on ? [.34, .14] : [.2, .07], [0, 255], m);
		g.drawRoundRect(x, y, w, h, e, e);
		g.endFill();
		g.lineStyle(1, colour, on ? .6 : .32);
		g.drawRoundRect(x + .5, y + .5, w - 1, h - 1, Math.max(e - 1, 0), Math.max(e - 1, 0));
		g.lineStyle();
	}

	function pill(value:String, right:Float, y:Float, height:Float, pad:Float, baseline:Float, colour:Int, fill:Int, alpha:Float, lineAlpha:Float):Float {
		var tf = field(value, 11, colour, LABEL);
		var left = right - pad - tf.textWidth - pad;
		box(left, y, right - left, height, height / 2, fill, alpha, lineAlpha, fill);
		place(tf, left + pad, baseline);
		return left;
	}

	static function client():Bool {
		if (fontlib == null) {
			var tf = new TextField();
			tf.embedFonts = true;
			tf.autoSize = TextFieldAutoSize.LEFT;
			tf.defaultTextFormat = new TextFormat("$FieldFont", 12);
			tf.text = "0";
			fontlib = tf.textWidth > 0;
		}
		return fontlib;
	}

	function field(value:String, size:Float, colour:Int, spacing:Float = 0):TextField {
		var name = !clientFonts ? font : size >= 18 ? "$TitleFont" : "$FieldFont";
		var format = new TextFormat(name, size, colour);
		format.letterSpacing = spacing;
		format.kerning = true;
		var tf = new TextField();
		tf.embedFonts = true;
		tf.selectable = false;
		tf.mouseEnabled = false;
		tf.autoSize = TextFieldAutoSize.LEFT;
		tf.defaultTextFormat = format;
		tf.text = value;
		return tf;
	}

	function place(tf:TextField, x:Float, y:Float, align:Float = 0):Float {
		var width = tf.textWidth;
		// A text field keeps a gutter of 2 px around its text.
		tf.x = x - align * width - 2;
		tf.y = y - 2 - tf.getLineMetrics(0).ascent;
		layer.addChild(tf);
		return x - align * width + width;
	}

	function text(value:String, size:Float, colour:Int, x:Float, y:Float, align:Float = 0, spacing:Float = 0, max:Float = -1):Float {
		if (value == null || value == "")
			return x;
		var tf = field(value, size, colour, spacing);
		var cut = value;
		while (max >= 0 && cut.length > 0 && tf.textWidth > max) {
			cut = cut.substr(0, cut.length - 1);
			tf.text = StringTools.rtrim(cut) + "…";
		}
		return place(tf, x, y, align);
	}

	function label(value:String, x:Float, y:Float, ?colour:Int, align:Float = 0, max:Float = -1):Float {
		return text(value, 11, colour == null ? MUTED : colour, x, y, align, LABEL, max);
	}

	static function main() {
		var card = new Card();
		flash.Lib.current.addChild(card);
		(cast flash.Lib.current : flash.Boot).card = card;
	}
}
