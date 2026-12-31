/* Marginova site settings. Fill these in, save, and every page updates.
   Leave a value as "" to keep it hidden on the site. */
window.MARGINOVA = {
  email: "",         // e.g. "hello@yourdomain.com"
  phone: "",         // e.g. "+44 20 7946 0000"
  whatsapp: "",      // digits only, with country code, e.g. "447700900000"
  linkedin: "",      // full address, e.g. "https://www.linkedin.com/company/..."
  location: "",      // e.g. "London, United Kingdom"
  inbox: "https://script.google.com/macros/s/AKfycbzu8nROLiry8CZw7EBmNY9SLhHHfNzwpYEvdsN1KkhhN69CIAjBYrqPnMJiAg051u6Q/exec",         // the web address of your Marginova admin inbox. Contact messages, report downloads, course sign-ups and visit counts go there. Empty turns them off.
  formEndpoint: "",  // instead of the inbox, for messages and downloads only: a form service address, e.g. "https://formspree.io/f/abcdwxyz". It receives the emails visitors leave.
  community: "",     // the invite link of your WhatsApp group, e.g. "https://chat.whatsapp.com/...". Empty hides every WhatsApp group button.
  entryForm: "",     // student competitions: the address of the form where students send their entry, e.g. a Google Form that accepts files
  signImage: "assets/img/certificate-sign.png",      // the signature on course certificates, on a clear background, e.g. "assets/img/sign.png". Empty prints "Issued by Marginova".
  signTitle: "CEO of Marginova",         // printed under the signature
  siteUrl: "https://marginovaai.com"  // e.g. "https://www.yourdomain.com". Used by _build/build.mjs for search and sharing tags.
};
