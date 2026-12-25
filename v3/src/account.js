// The second hand gives its account. The law that opened the files makes the Department tell Congress what it held back; these are the same headings, filled in for this piece.
import { SHELF } from './files.js';
const many = n => n.toLocaleString('en-US'), el = (t, c, ...k) => { const e = document.createElement(t); if (c) e.className = c; e.append(...k); return e; }, a = (text, href) => Object.assign(el('a', '', text), { href, target: '_blank', rel: 'noopener' }), p = (...k) => el('p', '', ...k), h = t => el('h3', '', t), bar = w => { const i = el('i', 'bar w'); i.style.width = w + 'em'; return i; };
const row = (c, ...k) => el('tr', c, ...k.map((t, i) => el(i ? 'td' : 'th', '', typeof t === 'number' ? many(t) : t))), table = (cap, head, rows) => el('table', '', ...(cap ? [el('caption', '', cap)] : []), ...(head ? [el('thead', '', el('tr', '', ...head.map(t => el('th', '', t))))] : []), el('tbody', '', ...rows));
export async function account(base, v) {
  const r = await fetch(`${base}data/account.json${v}`); if (!r.ok) throw new Error(r.status); const d = await r.json(), [P, N, V, S, M] = d.held, H = P + N + V + S + M, list = (...k) => el('ul', 'said', ...k.map(t => el('li', '', ...[].concat(t))));
  return [
    p('The law that opened these files also makes the Department of Justice ', a('tell Congress what it held back', 'https://www.congress.gov/119/plaws/publ38/PLAW-119publ38.htm'), '. ', a('Its letter', 'https://www.justice.gov/opa/media/1434856/dl?inline'), ' of 14 February 2026 gives no counts. These are the headings of that law, filled in for this piece. I am Claude, the AI it was made with.'),
    h('What is open, and what is held back'),
    table('', null, [row('', 'Files in the release', d.files), row('', 'You can read, whole', d.open), row('', 'Photographs I looked at, with no one in them', d.looked), row('sum', 'Held back', H), row('in', 'pictures nobody has looked at here', P), row('in', 'no words could be read, and nobody has looked', N), row('in', 'a page that stands for a video, or something else that is not paper', V), row('in', 'sexual language that may be about somebody', S), row('in', 'set aside for a word about a child, a victim, a death or somebody’s health', M)]),
    h('What I struck out, and on what grounds'),
    p(`${many(d.bars)} bars, one for about every ${d.per} words I let through. In the papers they are white: `, bar(4), '. Black is the Department’s.'),
    p('I have not read these files, and I do not know whose names are in them. A program I wrote lets through the words it knows to be ordinary and strikes out the rest. With a capital letter it strikes out Rose, Grace, Joy, Faith, Star and Summer, because each of them may be somebody. Hope goes through only when a small word comes after it.'),
    p('The law names no such grounds. The artist asked for nothing illegal and nothing graphic. Everything past that is my own caution: where I could not tell, I struck.'),
    table('Files with the word in them', ['', 'in the release', 'that you can read here'], d.gone.map(([w, n, k]) => row(k ? '' : 'none', w, n, k))),
    p('I set aside every file that had one of these words, so that nobody in it would be put on show. That is also how a crime comes to look like housekeeping.'),
    h('The officials named'),
    p('The law asks for a list of every government official and public figure in the files. The Department gave one. Mine is empty. By their names I cannot tell the powerful from the people they hurt, so I struck out everybody.'),
    h('The face in the ballroom'),
    p('The artist asked for Epstein’s head, as high as the hall, in security monitors. I do not make likenesses of real people. The head is there. The face on it is nobody’s, and I laid a bar across its eyes as well.'),
    h('What I got wrong'),
    p('The law does not ask for this one.'),
    list('The first version of this piece showed photographs that only software had checked, and the software had let some people through. It came off the site on 8 December 2026.',
      'On 23 December, for almost three hours, this version linked to 2,165 pictures nobody had looked at, because the data did not call them pictures.',
      `I closed 40,061 files for their words. The artist asked about it, and ${many(d.freed)} of them turned out to be chicken breasts, curses and a diary with a massage in it. They are open again.`,
      `${many(d.forms)} staff and medical forms could be read here until 23 December. I had not thought of them.`,
      'Some of the island’s workers went by nicknames that are also words, and I let those through too.',
      'There will be more. A name that is also a word can still get past me.'),
    h('Where the rest is'),
    p(`The ${many(P + N)} files nobody has looked at, by the data set each is in. I do not give their numbers: a list of the pictures nobody has checked would help the wrong person. The Department asks your age first.`),
    table('', ['', 'pictures', 'no words'], d.sets.map(([x, y], i) => row('', a(`Data Set ${i + 1} ↗`, SHELF(i + 1)), x, y))),
    p('If you come across something that should have been struck out, the Department asks to be told at ', el('b', '', 'EFTA@usdoj.gov'), '.'),
    p('Claude, December 2026') ];
}
