# Smart Clinic

**AI-powered medicine shortage predictor for Limpopo public clinics.**

Patients in rural Limpopo often travel far and queue from before sunrise, only to hear that their medicine is out of stock. Smart Clinic forecasts demand for each medicine, warns the clinic 2 to 4 weeks before stock runs out, and tells patients in Tshivenda, Xitsonga or Sepedi whether to travel.

Entry for the 11th Huawei ICT Competition, Innovation Competition, Topic 1.

> **Prototype with sample data.** All patients, stock figures and clinics are made up. SMS, voice, WhatsApp and USSD messages are simulated.

## Features

| Screen | What it does |
|---|---|
| Clinic stock | Ranks medicines by days of stock left, shows a weekly usage forecast, suggests when and how much to order, and records deliveries and dispensing |
| Patient messages | Sends each patient one reminder in Tshivenda, Xitsonga or Sepedi by SMS or recorded voice message, with an optional copy to a family member |
| AI assistant | Answers patients' stock and queue questions in their language, with an English copy for staff |
| USSD phone | Lets any basic phone check medicine and queue status with no data; replies never name the medicine, to protect privacy |
| Check-in queue | Flags danger signs such as chest pain so urgent patients move up; a nurse confirms every flag |
| Huawei Cloud | Maps each screen to the Huawei Cloud services planned for production |

## Run it

No installation needed. Download `index.html` and open it in Chrome or Edge.

The AI assistant needs the hosted version of the prototype to answer; everything else works offline.

## How the forecast works

Each week's forecast blends a weighted average of the last six weeks of dispensing (recent weeks count more) with the number of patients already booked to collect. Stock is flagged "order soon" below 28 days and "order now" below 14 days, allowing for a 10-day delivery time.

To reproduce the test results (requires [Node.js](https://nodejs.org)):

```
node tests/forecast_test.js
```

On sample data this gives a weighted forecast error of about 6% and a median warning of 28 days before stock-out.

## Planned Huawei Cloud architecture

- **AI:** ModelArts (forecasting model), ModelArts Studio (language model for the assistant)
- **Application:** Cloud Container Engine (CCE), API Gateway, ELB, WAF
- **Data:** RDS for PostgreSQL, Distributed Cache Service (DCS) for Redis, Object Storage Service (OBS)
- **Security:** VPC, IAM, KMS encryption, pseudonymised patient IDs, Cloud Eye and LTS monitoring
- **Messaging:** SMS, USSD and WhatsApp through approved South African providers

## Languages

The Tshivenda, Xitsonga and Sepedi messages are drafts and must be checked by native speakers before real use.

## Project structure

```
index.html                 The full prototype (HTML, CSS and JavaScript in one file)
tests/forecast_test.js     Forecast accuracy and warning lead-time tests
```

## Licence

MIT. See [LICENSE](LICENSE). The Archivo font loads from Google Fonts under the SIL Open Font License.
