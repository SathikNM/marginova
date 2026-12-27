// The recorded FP&A courses that are on the site, in the order students should take them.
// To add one: put its module here, its files in downloads/KEY, its videos in videos/KEY and its lesson lengths in times.json.
import * as foundations from './foundations.mjs';
export const recorded = [foundations].map(m => ({ ...m.course, lessons: m.lessons }));
