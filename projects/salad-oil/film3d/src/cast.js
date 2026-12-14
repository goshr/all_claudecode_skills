import { makeHuman } from './human.js';
// Salad Oil cast: every person a different face, build and outfit (matches the 2D film's cast)
export const CAST = {
  tino:     ['suit', { skin: 0xc9926a, hair: 'bald', hairColor: 0x1c1410, width: 1.38, height: 0.9, nose: 1.5, cigar: true, suit: 0x5a3b22, tie: 0xd4a017, headShape: [1.12, 0.95, 1.02] }],
  insp:     ['work', { skin: 0xf0c8a8, hair: 'side', hairColor: 0x7a5a3a, height: 1.08, width: 0.86, nose: 1.3, glasses: 'square', hat: 'hardhat', suit: 0xb59a68, pants: 0x8f7a52, headShape: [0.95, 1.12, 1] }],
  banker:   ['suit', { skin: 0xe9b896, hair: 'side', hairColor: 0xb8b8b8, mustache: 'thin', glasses: 'round', glassColor: 0xc9a440, suit: 0x1f2b4a, tie: 0xb0201e, vest: 0x2c3a5e, headShape: [1.05, 0.98, 1] }],
  clerk:    ['dress', { skin: 0x8a5a3c, hair: 'bob', hairColor: 0x1a1010, glasses: 'round', glassColor: 0xc0242a, earrings: true, suit: 0x1f8a86, lip: 0x9a3a3a, height: 0.95, width: 0.92 }],
  buffett:  ['suit', { skin: 0xf2c9a8, hair: 'side', hairColor: 0x9a6a40, glasses: 'thick', suit: 0x2c2c30, shirt: 0xffffff, tie: 0x23252b, headShape: [0.94, 1.12, 1], nose: 1.15 }],
  lender_a: ['suit', { skin: 0xf0c0a0, hair: 'side', hairColor: 0xc46a2a, mustache: 'thin', hat: 'fedora', suit: 0x6b6e74, tie: 0x2a7a3a, width: 1.08 }],
  lender_b: ['suit', { skin: 0x6b4430, hair: 'quiff', hairColor: 0x141010, glasses: 'round', glassColor: 0x222222, suit: 0x23262c, tie: 0xd4a017, nose: 1.25 }],
  lender_c: ['suit', { skin: 0xe0b090, hair: 'bald', hairColor: 0xd0d0d0, mustache: 'walrus', beardColor: 0xdedede, suit: 0x4a3a2a, tie: 0x5a1a1a, height: 1.04, headShape: [0.95, 1.1, 1], nose: 1.4 }],
};
export function person(key) { const [o, opts] = CAST[key]; return makeHuman(o, opts); }
