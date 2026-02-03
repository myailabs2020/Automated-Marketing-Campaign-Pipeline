// AIRTABLE SCRIPTING BLOCK
let table = base.getTable('Campaigns');
let record = await input.recordAsync('Select a Campaign', table);

if (record) {
    output.text(`🚀 Triggering AI for ${record.name}...`);
    
    // REPLACE WITH YOUR NGROK OR SERVER URL
    let apiUrl = 'https://your-api-url.com/generate-strategy';
    let apiKey = 'YOUR_INTERNAL_API_KEY'; // Matches .env

    let response = await remoteFetchAsync(apiUrl, {
        method: 'POST',
        body: JSON.stringify({ campaign_id: record.id }),
        headers: { 
            'Content-Type': 'application/json',
            'X-API-Key': apiKey 
        }
    });

    let data = await response.json();
    if (response.status === 200) {
        output.text(`✅ Success! ReqID: ${data.request_id}`);
    } else {
        output.text(`❌ Error: ${data.error}`);
    }
}