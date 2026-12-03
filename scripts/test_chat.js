const testQueries = [
  'hello',
  'hi',
  'properties in paldi',
  'symbolic properties',
  'flats under 20 lakhs',
  'tell me about #910001',
  'commercial properties',
  'what is the auction date for #891198',
  'invalid query 12345!@#$',
  'give me plots',
  'who is the borrower for 910002',
  'is there any property in surat?',
  '',
  ' '
];

async function run() {
  for (const q of testQueries) {
    try {
      const res = await fetch('http://localhost:8001/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: q })
      });
      const data = await res.json();
      console.log(`Query: "${q}" -> Status: ${res.status}, Success: ${data.success}, Matched: ${(data.matchedProperties || []).length}, Reply length: ${(data.reply || '').length}`);
    } catch (e) {
      console.error(`Query: "${q}" -> ERROR: ${e.message}`);
    }
  }
}
run();
