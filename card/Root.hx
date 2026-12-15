import haxe.macro.Context;
import haxe.macro.Expr;

// The mod reaches the card as movie.root.card. Haxe's classes are sealed, so flash.Boot must declare it.
class Root {
	public static function build():Array<Field> {
		// fromCodePoint needs flash.utils.Endian, which no film of the client uses (Error #1014).
		var fields = [for (f in Context.getBuildFields()) if (f.name != "fromCodePoint") f];
		var pos = Context.currentPos();
		fields.push({
			name: "card",
			access: [APublic],
			kind: FVar(macro :flash.display.Sprite),
			meta: [{name: ":keep", pos: pos}],
			pos: pos
		});
		return fields;
	}
}
