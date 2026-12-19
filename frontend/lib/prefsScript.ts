/**
 * Runs before the first paint. Motion starts on even when the device asks for less of it: many
 * Windows PCs have animation effects off without the owner knowing, and the site then looks broken.
 * The switch in the header turns it off on every page and every screen size.
 */
export const prefsScript = `(function(){var m;try{m=localStorage.getItem('clearcar-animation')}catch(e){}
document.documentElement.dataset.motion=m==='off'?'off':'on';})()`;
