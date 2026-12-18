#!/usr/bin/env python3
"""
Builds the 100% client-side, $0/mo Programmatic SEO AWS & AI Developer Tools Hub:
https://gabhack.github.io/aws-cloud-tools/
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
BASE_URL = "https://gabhack.github.io/aws-cloud-tools"
INDEXNOW_KEY = "9f4b2c7e1a8d4053b6e91c2f7a4d8e10"
TODAY = "2026-12-13"

TOOLS = [
    {
        "slug": "aws-iam-policy-auditor",
        "short": "IAM Policy Auditor",
        "title": "AWS IAM Policy Least-Privilege Auditor & Wildcard Fixer (Free Online Tool)",
        "desc": "Paste any AWS IAM JSON policy to instantly detect Action:* wildcards, Resource:* over-permissions, privilege escalation vectors (iam:PassRole, sts:AssumeRole), and get a 0-100 least-privilege score in your browser.",
        "badge": "AWS SECURITY · ZERO CREDENTIALS",
        "h1": "AWS IAM Policy Least-Privilege Auditor",
        "lead": "Paste any IAM JSON policy below to audit wildcard actions, open resources, and privilege escalation risks 100% locally in your browser.",
        "cta_text": "Want automated AWS FinOps & IAM checks in CI/CD & VS Code?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Does this IAM policy auditor send my JSON to a server?", "No. 100% of parsing and security rule evaluation runs client-side in your browser JavaScript with zero network uploads."),
            ("What IAM risks does it detect?", "It flags full wildcard Actions (*), wildcard service actions (s3:*, iam:*), Resource:*, NotAction/NotResource anti-patterns, missing Condition blocks on sensitive actions, and privilege escalation permissions like iam:PassRole and iam:AttachUserPolicy."),
            ("How can I pass AWS security questions on SAA-C03 or DVA-C03?", "Practice 15 free AWS IAM & Security scenarios on CloudCert Lab or unlock all 2,860 multi-cloud scenarios for $19.99 one-time on Gumroad.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label for="iamInput" class="lbl">Paste AWS IAM Policy JSON</label>
            <textarea id="iamInput" rows="16" class="code-area">{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:*", "iam:PassRole"],
      "Resource": "*"
    }
  ]
}</textarea>
            <div class="btn-row">
              <button class="btn btn-primary" onclick="auditIAM()">Audit IAM Policy →</button>
              <button class="btn" onclick="loadSafeSample()">Load Least-Privilege Sample</button>
            </div>
          </div>
          <div class="card">
            <div class="lbl">Audit Result &amp; Security Score</div>
            <div id="iamScore" class="score-pill">Click "Audit IAM Policy" to analyze</div>
            <div id="iamFindings" class="findings"></div>
          </div>
        </div>
        <script>
        function loadSafeSample(){
          document.getElementById('iamInput').value = JSON.stringify({
            Version: "2012-10-17",
            Statement: [{
              Sid: "ReadOnlyOrderBucket",
              Effect: "Allow",
              Action: ["s3:GetObject", "s3:ListBucket"],
              Resource: ["arn:aws:s3:::prod-orders-bucket", "arn:aws:s3:::prod-orders-bucket/*"],
              Condition: { Bool: { "aws:SecureTransport": "true" } }
            }]
          }, null, 2);
          auditIAM();
        }
        function auditIAM(){
          const out = document.getElementById('iamFindings');
          const scoreEl = document.getElementById('iamScore');
          try {
            const doc = JSON.parse(document.getElementById('iamInput').value);
            const stmts = Array.isArray(doc.Statement) ? doc.Statement : (doc.Statement ? [doc.Statement] : []);
            let score = 100;
            const findings = [];
            if (!stmts.length) { findings.push(['HIGH', 'No Statement array found in IAM document.']); score -= 40; }
            stmts.forEach((s, i) => {
              const eff = s.Effect || 'Allow';
              const acts = Array.isArray(s.Action) ? s.Action : (s.Action ? [s.Action] : []);
              const ress = Array.isArray(s.Resource) ? s.Resource : (s.Resource ? [s.Resource] : []);
              if (eff === 'Allow') {
                if (acts.includes('*')) { score -= 45; findings.push(['CRITICAL', `Statement #${i+1}: Full wildcard Action "*" grants administrator-level API access. Restrict to explicit service:Action pairs.`]); }
                acts.filter(a => a !== '*' && a.endsWith(':*')).forEach(a => { score -= 20; findings.push(['HIGH', `Statement #${i+1}: Service wildcard "${a}" violates least privilege. Enumerate exact read/write actions.`]); });
                const esc = ['iam:PassRole','iam:CreateAccessKey','iam:AttachUserPolicy','iam:PutUserPolicy','sts:AssumeRole','lambda:UpdateFunctionCode'];
                acts.filter(a => esc.includes(a)).forEach(a => {
                  if (!s.Condition) { score -= 18; findings.push(['HIGH', `Statement #${i+1}: Privilege escalation action "${a}" used without a Condition block (e.g., iam:PassedToService).`]); }
                });
                if (ress.includes('*')) { score -= 20; findings.push(['MEDIUM', `Statement #${i+1}: Wildcard Resource "*" detected. Scope down to specific ARNs (account/region/resource).`]); }
                if (s.NotAction) { score -= 25; findings.push(['HIGH', `Statement #${i+1}: Allow + NotAction is dangerous and can grant unintended access as AWS adds new services.`]); }
                if (!s.Condition) { score -= 5; findings.push(['INFO', `Statement #${i+1}: Consider adding a Condition (aws:SecureTransport, aws:PrincipalOrgID, or aws:SourceVpce).`]); }
              }
            });
            score = Math.max(0, score);
            scoreEl.innerHTML = `Security Score: <strong>${score}/100</strong> · ${findings.length === 0 ? 'Clean Least-Privilege Policy' : findings.length + ' Finding(s)'}`;
            scoreEl.className = 'score-pill ' + (score >= 85 ? 'good' : score >= 55 ? 'warn' : 'bad');
            out.innerHTML = findings.length
              ? findings.map(f => `<div class="finding f-${f[0].toLowerCase()}"><strong>[${f[0]}]</strong> ${f[1]}</div>`).join('')
              : '<div class="finding f-good"><strong>[PASS]</strong> No wildcard or privilege-escalation issues detected!</div>';
          } catch (e) {
            scoreEl.className = 'score-pill bad';
            scoreEl.textContent = 'Invalid JSON';
            out.innerHTML = `<div class="finding f-critical"><strong>[JSON ERROR]</strong> ${e.message}</div>`;
          }
        }
        window.addEventListener('DOMContentLoaded', auditIAM);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-llm-cost-calculator",
        "short": "Bedrock & LLM Cost Calc",
        "title": "AWS Bedrock & LLM API Token Cost Calculator (Prompt Caching & Batch 2026)",
        "desc": "Calculate monthly and annual AWS Bedrock, Claude, Amazon Nova, OpenAI GPT-4o, and Gemini API token spend — plus instant Prompt Caching (up to 90% off) and Batch Inference (50% off) savings.",
        "badge": "AI FINOPS · 2026 PRICING",
        "h1": "AWS Bedrock & LLM Token Cost Calculator",
        "lead": "Estimate real monthly LLM spend across Amazon Bedrock, OpenAI, and Gemini models — and see how much Prompt Caching and Batch API cut your bill.",
        "cta_text": "Need an automated AWS & LLM FinOps Guard inside VS Code or GitHub Actions?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=tool-cta&utm_campaign=bedrock-calc",
        "cta_btn": "Get AWS FinOps & AI Kits on Gumroad →",
        "faqs": [
            ("How much does Amazon Bedrock Prompt Caching save?", "Prompt Caching cuts repeated system prompt and RAG context input token costs by up to 90% on supported Claude and Amazon Nova models."),
            ("When should I switch from On-Demand to Batch Inference?", "For asynchronous workloads like nightly document extraction, eval suites, or bulk summarization, AWS Bedrock Batch Inference reduces token pricing by 50%."),
            ("Does this tool track my prompts or API keys?", "No. All pricing math runs 100% locally in your browser.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="llmModel">Model (Input / Output per 1M tokens)</label>
            <select id="llmModel" class="input" onchange="calcLLM()">
              <option value="3.00,15.00">Anthropic Claude 3.7 / 4 Sonnet — $3.00 / $15.00</option>
              <option value="0.80,4.00">Anthropic Claude 3.5 Haiku — $0.80 / $4.00</option>
              <option value="0.80,3.20">Amazon Nova Pro (Bedrock) — $0.80 / $3.20</option>
              <option value="0.06,0.24">Amazon Nova Lite (Bedrock) — $0.06 / $0.24</option>
              <option value="2.50,10.00">OpenAI GPT-4o — $2.50 / $10.00</option>
              <option value="0.15,0.60">OpenAI GPT-4o mini — $0.15 / $0.60</option>
              <option value="0.15,0.60">Google Gemini 2.5 Flash — $0.15 / $0.60</option>
            </select>
            <label class="lbl" for="reqDay">Requests per Day</label>
            <input id="reqDay" type="number" class="input" value="5000" min="1" oninput="calcLLM()" />
            <label class="lbl" for="inTok">Avg Input Tokens / Request (system + RAG + user)</label>
            <input id="inTok" type="number" class="input" value="2500" min="1" oninput="calcLLM()" />
            <label class="lbl" for="outTok">Avg Output Tokens / Request</label>
            <input id="outTok" type="number" class="input" value="400" min="1" oninput="calcLLM()" />
            <label class="lbl" for="cachePct">Cacheable Input Prefix % (System Prompt / Docs): <span id="cacheLbl">70%</span></label>
            <input id="cachePct" type="range" min="0" max="95" value="70" oninput="document.getElementById('cacheLbl').textContent=this.value+'%'; calcLLM();" />
          </div>
          <div class="card">
            <div class="lbl">Projected Monthly &amp; Annual Spend</div>
            <div id="llmOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcLLM(){
          const [inP, outP] = document.getElementById('llmModel').value.split(',').map(Number);
          const reqDay = Math.max(0, Number(document.getElementById('reqDay').value)||0);
          const inTok = Math.max(0, Number(document.getElementById('inTok').value)||0);
          const outTok = Math.max(0, Number(document.getElementById('outTok').value)||0);
          const cachePct = (Number(document.getElementById('cachePct').value)||0)/100;
          const mReq = reqDay * 30;
          const mInM = (mReq * inTok) / 1e6;
          const mOutM = (mReq * outTok) / 1e6;
          const baseMo = mInM * inP + mOutM * outP;
          const cachedInCost = (mInM * (1 - cachePct) * inP) + (mInM * cachePct * inP * 0.10);
          const cachedMo = cachedInCost + mOutM * outP;
          const batchMo = baseMo * 0.5;
          const saveCacheYr = (baseMo - cachedMo) * 12;
          document.getElementById('llmOut').innerHTML = `
            <div class="m-row"><span>Standard On-Demand / Month</span><strong>$${baseMo.toFixed(2)} USD</strong></div>
            <div class="m-row"><span>Standard Annual Spend</span><strong>$${(baseMo*12).toFixed(2)} USD</strong></div>
            <div class="m-row good"><span>With Prompt Caching (90% off cached prefix)</span><strong>$${cachedMo.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With Batch Inference (50% off async)</span><strong>$${batchMo.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annual Savings from Prompt Caching</span><strong>$${saveCacheYr.toFixed(2)} /yr</strong></div>
            <div class="m-note">Monthly volume: ${(mReq).toLocaleString()} reqs · ${mInM.toFixed(1)}M input tokens · ${mOutM.toFixed(1)}M output tokens.</div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcLLM);
        </script>
        """
    },
    {
        "slug": "aws-eventbridge-cron-builder",
        "short": "EventBridge Cron Builder",
        "title": "AWS EventBridge 6-Field Cron Expression Builder & Terraform Generator",
        "desc": "Build and validate AWS EventBridge / CloudWatch 6-field cron expressions (minutes, hours, day-of-month, month, day-of-week, year) with instant Terraform aws_cloudwatch_event_rule code.",
        "badge": "AWS SERVERLESS · TERRAFORM",
        "h1": "AWS EventBridge 6-Field Cron Builder",
        "lead": "Unlike 5-field Linux cron, AWS EventBridge requires 6 fields and a '?' in either Day-of-Month or Day-of-Week. Build, validate, and export Terraform instantly.",
        "cta_text": "Preparing for AWS Developer Associate (DVA-C03) or SAA-C03?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-dva-c03/",
        "cta_btn": "Take 15 Free AWS DVA-C03 Questions →",
        "faqs": [
            ("Why does AWS EventBridge reject standard Linux 5-field cron?", "AWS EventBridge requires a 6th field (Year) and forbids specifying both Day-of-Month and Day-of-Week simultaneously — one of them must be '?'. "),
            ("What timezone does AWS EventBridge cron use?", "Classic EventBridge Rules run in UTC, while EventBridge Scheduler supports explicit IANA timezones (e.g., America/New_York or America/Bogota).")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <div class="lbl">Quick Presets</div>
            <div class="btn-row" style="margin-bottom:0.8rem;">
              <button class="btn" onclick="setCron('0','12','*','*','?','*')">Daily 12:00 UTC</button>
              <button class="btn" onclick="setCron('*/15','*','*','*','?','*')">Every 15 min</button>
              <button class="btn" onclick="setCron('0','14','?','*','MON-FRI','*')">Weekdays 14:00 UTC</button>
              <button class="btn" onclick="setCron('0','0','1','*','?','*')">1st of Month</button>
            </div>
            <div class="cron-inputs">
              <div><label class="lbl">Minute</label><input id="cMin" class="input" value="0" oninput="buildCron()" /></div>
              <div><label class="lbl">Hour (UTC)</label><input id="cHr" class="input" value="12" oninput="buildCron()" /></div>
              <div><label class="lbl">Day-of-Month</label><input id="cDom" class="input" value="?" oninput="buildCron()" /></div>
              <div><label class="lbl">Month</label><input id="cMon" class="input" value="*" oninput="buildCron()" /></div>
              <div><label class="lbl">Day-of-Week</label><input id="cDow" class="input" value="MON-FRI" oninput="buildCron()" /></div>
              <div><label class="lbl">Year</label><input id="cYr" class="input" value="*" oninput="buildCron()" /></div>
            </div>
          </div>
          <div class="card">
            <div class="lbl">AWS EventBridge Expression &amp; Terraform</div>
            <div id="cronStatus" class="score-pill good">Valid 6-field AWS Cron</div>
            <pre id="cronCode" class="code-out"></pre>
          </div>
        </div>
        <script>
        function setCron(a,b,c,d,e,f){
          ['cMin','cHr','cDom','cMon','cDow','cYr'].forEach((id,i)=>document.getElementById(id).value=[a,b,c,d,e,f][i]);
          buildCron();
        }
        function buildCron(){
          const [m,h,dom,mon,dow,yr] = ['cMin','cHr','cDom','cMon','cDow','cYr'].map(id=>document.getElementById(id).value.trim()||'*');
          const expr = `cron(${m} ${h} ${dom} ${mon} ${dow} ${yr})`;
          const st = document.getElementById('cronStatus');
          const validQ = (dom === '?' && dow !== '?') || (dow === '?' && dom !== '?');
          if (!validQ) {
            st.className = 'score-pill bad';
            st.textContent = 'AWS Error: Exactly ONE of Day-of-Month or Day-of-Week must be "?"';
          } else {
            st.className = 'score-pill good';
            st.textContent = 'Valid AWS EventBridge 6-Field Expression';
          }
          document.getElementById('cronCode').textContent = `# AWS EventBridge Schedule Expression\n${expr}\n\n# Terraform Snippet\nresource "aws_cloudwatch_event_rule" "scheduled_job" {\n  name                = "my-scheduled-job"\n  schedule_expression = "${expr}"\n}`;
        }
        window.addEventListener('DOMContentLoaded', buildCron);
        </script>
        """
    },
    {
        "slug": "aws-fargate-ecs-cost-calculator",
        "short": "ECS Fargate Cost Calc",
        "title": "AWS ECS Fargate Pricing Calculator (ARM64 Graviton & Spot Savings 2026)",
        "desc": "Calculate monthly AWS ECS Fargate costs in us-east-1 across x86_64, ARM64 Graviton (~20% cheaper), and Fargate Spot (~70% off) with instant task sizing.",
        "badge": "AWS CONTAINERS · FINOPS",
        "h1": "AWS ECS Fargate Cost & Graviton Savings Calculator",
        "lead": "Compare standard x86_64 Fargate vs ARM64 Graviton and Fargate Spot pricing in us-east-1 before deploying containers.",
        "cta_text": "Want to automate AWS waste audits across EBS, NAT Gateway, RDS & ECS?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Clone AWS FinOps Guard (Open-Core) →",
        "faqs": [
            ("How much cheaper is AWS Fargate on ARM64 Graviton?", "Fargate ARM64 Graviton costs roughly 20% less per vCPU-hour and GB-hour than x86_64 while delivering equal or better performance for Node.js, Python, and Go containers."),
            ("When is Fargate Spot safe to use?", "Use Fargate Spot (up to 70% savings) for fault-tolerant workers, batch queues, and dev/staging environments; combine with On-Demand base capacity for production APIs.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="fgTasks">Number of Running Tasks</label>
            <input id="fgTasks" type="number" class="input" value="2" min="1" oninput="calcFG()" />
            <label class="lbl" for="fgCpu">vCPU per Task</label>
            <select id="fgCpu" class="input" onchange="calcFG()">
              <option value="0.25">0.25 vCPU</option>
              <option value="0.5" selected>0.5 vCPU</option>
              <option value="1">1 vCPU</option>
              <option value="2">2 vCPU</option>
              <option value="4">4 vCPU</option>
            </select>
            <label class="lbl" for="fgMem">Memory (GB) per Task</label>
            <input id="fgMem" type="number" class="input" value="1" min="0.5" step="0.5" oninput="calcFG()" />
            <label class="lbl" for="fgHrs">Hours per Day (24 = always-on)</label>
            <input id="fgHrs" type="number" class="input" value="24" min="1" max="24" oninput="calcFG()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly &amp; Annual Fargate Cost (us-east-1)</div>
            <div id="fgOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcFG(){
          const t = Math.max(1, Number(document.getElementById('fgTasks').value)||1);
          const cpu = Number(document.getElementById('fgCpu').value)||0.5;
          const mem = Math.max(0.5, Number(document.getElementById('fgMem').value)||1);
          const hrs = Math.min(24, Math.max(1, Number(document.getElementById('fgHrs').value)||24)) * 30;
          const x86 = t * hrs * (cpu * 0.04048 + mem * 0.004445);
          const arm = t * hrs * (cpu * 0.03238 + mem * 0.00356);
          const spot = x86 * 0.30;
          document.getElementById('fgOut').innerHTML = `
            <div class="m-row"><span>Fargate Linux x86_64 (On-Demand)</span><strong>$${x86.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Fargate ARM64 Graviton (~20% off)</span><strong>$${arm.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Fargate Spot (~70% off)</span><strong>$${spot.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annual Graviton Savings vs x86</span><strong>$${((x86-arm)*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcFG);
        </script>
        """
    },
    {
        "slug": "aws-dynamodb-cost-calculator",
        "short": "DynamoDB Cost Calc",
        "title": "AWS DynamoDB On-Demand vs Provisioned Cost Calculator (RCU/WCU 2026)",
        "desc": "Compare AWS DynamoDB On-Demand vs Provisioned Capacity monthly costs based on reads/sec, writes/sec, item size (KB), and storage (GB).",
        "badge": "AWS DATABASE · FINOPS",
        "h1": "AWS DynamoDB On-Demand vs Provisioned Calculator",
        "lead": "Plug in your average reads/sec, writes/sec, and item size to instantly see whether DynamoDB On-Demand or Provisioned capacity is cheaper.",
        "cta_text": "Mastering DynamoDB capacity & hot partitions for AWS DVA-C03 / SAA-C03?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/",
        "cta_btn": "Launch Free CloudCert Lab Simulator →",
        "faqs": [
            ("How are DynamoDB WCU and RCU calculated?", "1 WCU handles one write up to 1 KB/sec. 1 RCU handles one strongly consistent read (or two eventually consistent reads) up to 4 KB/sec."),
            ("When is DynamoDB On-Demand cheaper than Provisioned?", "On-Demand wins for spiky, unpredictable, or low-utilization workloads (<20–30% average utilization). Provisioned wins for steady, predictable traffic.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="dbRps">Average Reads / Second (Eventually Consistent)</label>
            <input id="dbRps" type="number" class="input" value="50" min="0" oninput="calcDDB()" />
            <label class="lbl" for="dbWps">Average Writes / Second</label>
            <input id="dbWps" type="number" class="input" value="20" min="0" oninput="calcDDB()" />
            <label class="lbl" for="dbKb">Average Item Size (KB)</label>
            <input id="dbKb" type="number" class="input" value="2" min="1" oninput="calcDDB()" />
            <label class="lbl" for="dbGb">Table Storage (GB)</label>
            <input id="dbGb" type="number" class="input" value="25" min="0" oninput="calcDDB()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly Cost Comparison (us-east-1)</div>
            <div id="ddbOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcDDB(){
          const rps = Math.max(0, Number(document.getElementById('dbRps').value)||0);
          const wps = Math.max(0, Number(document.getElementById('dbWps').value)||0);
          const kb = Math.max(1, Number(document.getElementById('dbKb').value)||1);
          const gb = Math.max(0, Number(document.getElementById('dbGb').value)||0);
          const rcuUnits = Math.ceil(kb / 4) * 0.5;
          const wcuUnits = Math.ceil(kb / 1);
          const secMo = 2592000;
          const stor = gb * 0.25;
          const onDemand = stor + (rps * rcuUnits * secMo / 1e6) * 0.125 + (wps * wcuUnits * secMo / 1e6) * 0.625;
          const reqRCU = Math.ceil(rps * rcuUnits);
          const reqWCU = Math.ceil(wps * wcuUnits);
          const prov = stor + reqRCU * 0.00013 * 720 + reqWCU * 0.00065 * 720;
          const winner = onDemand < prov ? 'On-Demand' : 'Provisioned';
          document.getElementById('ddbOut').innerHTML = `
            <div class="m-row"><span>On-Demand Capacity (Pay-Per-Request)</span><strong>$${onDemand.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Provisioned (${reqRCU} RCU / ${reqWCU} WCU steady)</span><strong>$${prov.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Recommended Mode</span><strong>${winner} (saves $${Math.abs(onDemand-prov).toFixed(2)}/mo)</strong></div>
            <div class="m-note">Includes $${stor.toFixed(2)}/mo table storage ($0.25/GB).</div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcDDB);
        </script>
        """
    },
    {
        "slug": "terraform-aws-finops-linter",
        "short": "Terraform FinOps Linter",
        "title": "Terraform AWS FinOps & Security Linter (Free Browser Waste Checker)",
        "desc": "Paste Terraform (.tf) HCL code to instantly catch gp2 EBS waste, x86 vs Graviton overspend, expensive NAT Gateways, and unencrypted storage — 100% locally in your browser.",
        "badge": "TERRAFORM · FINOPS AS CODE",
        "h1": "Terraform AWS FinOps & Waste Linter",
        "lead": "Catch expensive AWS infrastructure mistakes before `terraform apply`. Paste any Terraform HCL snippet below for instant FinOps + security checks.",
        "cta_text": "Want automated Terraform FinOps checks on every Pull Request?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Install AWS FinOps Guard (CLI + VS Code) →",
        "faqs": [
            ("Why switch EBS volumes from gp2 to gp3 in Terraform?", "AWS EBS gp3 volumes cost 20% less per GB ($0.08 vs $0.10) and include 3,000 baseline IOPS + 125 MB/s throughput free regardless of volume size."),
            ("How much does a single idle AWS NAT Gateway cost?", "Each NAT Gateway costs ~$32.85/month ($0.045/hr) plus $0.045/GB processed. Replacing NAT Gateways for S3/DynamoDB traffic with free Gateway VPC Endpoints saves hundreds per year.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="tfInput">Paste Terraform (.tf) AWS Code</label>
            <textarea id="tfInput" rows="15" class="code-area">resource "aws_ebs_volume" "app_data" {
  availability_zone = "us-east-1a"
  size              = 500
  type              = "gp2"
}

resource "aws_instance" "api" {
  ami           = "ami-123456"
  instance_type = "m5.xlarge"
}

resource "aws_nat_gateway" "nat" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.pub.id
}</textarea>
            <div class="btn-row">
              <button class="btn btn-primary" onclick="lintTF()">Lint Terraform for Waste →</button>
            </div>
          </div>
          <div class="card">
            <div class="lbl">FinOps &amp; Security Findings</div>
            <div id="tfScore" class="score-pill">Click "Lint Terraform" to scan</div>
            <div id="tfFindings" class="findings"></div>
          </div>
        </div>
        <script>
        function lintTF(){
          const txt = document.getElementById('tfInput').value;
          const findings = [];
          if (/type\s*=\s*"gp2"/i.test(txt)) findings.push(['HIGH', 'EBS gp2 detected: Switch to type = "gp3" for instant 20% storage savings + 3,000 baseline IOPS.']);
          if (/instance_type\s*=\s*"(m5|c5|r5|t3)\./i.test(txt)) findings.push(['MEDIUM', 'Legacy x86 instance family (m5/c5/r5/t3): Evaluate AWS Graviton (m7g/c7g/t4g) for ~20% lower cost & higher performance.']);
          if (/aws_nat_gateway/i.test(txt) && !/aws_vpc_endpoint/i.test(txt)) findings.push(['MEDIUM', 'NAT Gateway (~$32.85/mo + $0.045/GB) without Gateway VPC Endpoints: Add free S3/DynamoDB Gateway Endpoints to cut data processing fees.']);
          if (/aws_ebs_volume/i.test(txt) && !/encrypted\s*=\s*true/i.test(txt)) findings.push(['HIGH', 'Unencrypted EBS volume: Add encrypted = true to meet AWS security & compliance baselines.']);
          if (/aws_db_instance/i.test(txt) && /publicly_accessible\s*=\s*true/i.test(txt)) findings.push(['CRITICAL', 'Publicly accessible RDS instance detected: Set publicly_accessible = false and place in private subnets.']);
          const sc = document.getElementById('tfScore');
          sc.className = 'score-pill ' + (findings.length === 0 ? 'good' : findings.length <= 2 ? 'warn' : 'bad');
          sc.textContent = findings.length ? `${findings.length} FinOps / Security Optimization(s) Found` : 'Clean Terraform Snippet!';
          document.getElementById('tfFindings').innerHTML = findings.length
            ? findings.map(f => `<div class="finding f-${f[0].toLowerCase()}"><strong>[${f[0]}]</strong> ${f[1]}</div>`).join('')
            : '<div class="finding f-good"><strong>[PASS]</strong> No common AWS FinOps waste patterns detected.</div>';
        }
        window.addEventListener('DOMContentLoaded', lintTF);
        </script>
        """
    },
    {
        "slug": "aws-lambda-cost-calculator",
        "short": "Lambda Cost Calc",
        "title": "AWS Lambda Pricing Calculator (ARM64 Graviton vs x86_64 & Free Tier 2026)",
        "desc": "Calculate monthly AWS Lambda request and GB-second duration costs across x86_64 and ARM64 Graviton (20% cheaper) with the permanent 1M requests / 400k GB-s Free Tier.",
        "badge": "AWS SERVERLESS · GRAVITON",
        "h1": "AWS Lambda Pricing & ARM64 Graviton Calculator",
        "lead": "Compute exact monthly GB-seconds and compare x86_64 ($0.0000166667/GB-s) vs ARM64 Graviton ($0.0000133334/GB-s — 20% off) including the permanent AWS Free Tier.",
        "cta_text": "Preparing for AWS Developer Associate (DVA-C03) Lambda & SnapStart questions?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-dva-c03/",
        "cta_btn": "Practice 15 Free DVA-C03 Questions →",
        "faqs": [
            ("How much cheaper is AWS Lambda on ARM64 Graviton?", "ARM64 Graviton cuts Lambda compute duration rates by 20% ($0.0000133334 vs $0.0000166667 per GB-second) and often executes Node.js/Python/Go faster for compounded savings."),
            ("Does AWS Lambda Free Tier expire after 12 months?", "No. The Lambda Free Tier (1,000,000 requests and 400,000 GB-seconds per month) is always free for all AWS accounts.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="lamReq">Monthly Invocations (Requests)</label>
            <input id="lamReq" type="number" class="input" value="10000000" min="0" oninput="calcLam()" />
            <label class="lbl" for="lamMs">Avg Duration (Milliseconds)</label>
            <input id="lamMs" type="number" class="input" value="200" min="1" oninput="calcLam()" />
            <label class="lbl" for="lamMb">Memory Allocated (MB)</label>
            <select id="lamMb" class="input" onchange="calcLam()">
              <option value="128">128 MB</option>
              <option value="256">256 MB</option>
              <option value="512" selected>512 MB</option>
              <option value="1024">1,024 MB</option>
              <option value="1769">1,769 MB (1 vCPU)</option>
              <option value="3008">3,008 MB</option>
            </select>
            <label class="lbl"><input id="lamFree" type="checkbox" checked onchange="calcLam()" /> Apply Permanent Free Tier (1M reqs + 400k GB-s)</label>
          </div>
          <div class="card">
            <div class="lbl">Monthly AWS Lambda Cost (us-east-1)</div>
            <div id="lamOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcLam(){
          const req = Math.max(0, Number(document.getElementById('lamReq').value)||0);
          const ms = Math.max(1, Number(document.getElementById('lamMs').value)||1);
          const mb = Number(document.getElementById('lamMb').value)||512;
          const free = document.getElementById('lamFree').checked;
          const gbs = (mb / 1024) * (ms / 1000) * req;
          const billReq = free ? Math.max(0, req - 1e6) : req;
          const billGbs = free ? Math.max(0, gbs - 400000) : gbs;
          const reqCost = (billReq / 1e6) * 0.20;
          const x86 = reqCost + billGbs * 0.0000166667;
          const arm = reqCost + billGbs * 0.0000133334;
          document.getElementById('lamOut').innerHTML = `
            <div class="m-row"><span>Total Compute Volume</span><strong>${Math.round(gbs).toLocaleString()} GB-s</strong></div>
            <div class="m-row"><span>x86_64 Monthly Cost</span><strong>$${x86.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>ARM64 Graviton Monthly Cost (20% off compute)</span><strong>$${arm.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annual Graviton Savings</span><strong>$${((x86-arm)*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcLam);
        </script>
        """
    },
    {
        "slug": "aws-s3-storage-cost-calculator",
        "short": "S3 Storage Calc",
        "title": "AWS S3 Storage Class Cost Calculator (Standard vs Intelligent-Tiering vs Glacier IR 2026)",
        "desc": "Compare monthly Amazon S3 costs across S3 Standard ($0.023/GB), S3 Intelligent-Tiering, and S3 Glacier Instant Retrieval ($0.004/GB + $0.03/GB retrieval) in us-east-1.",
        "badge": "AWS STORAGE · FINOPS",
        "h1": "AWS S3 Storage Class Cost Calculator",
        "lead": "Find the cheapest Amazon S3 storage class by factoring in total GB stored, monthly retrieval volume, and object count monitoring fees.",
        "cta_text": "Want automated AWS S3, EBS & RDS waste detection inside VS Code or CI/CD?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard (Free Open-Core) →",
        "faqs": [
            ("When is S3 Glacier Instant Retrieval cheaper than S3 Standard?", "Glacier Instant Retrieval ($0.004/GB — 83% cheaper than Standard) wins for cold archives stored 90+ days with rare reads (<60% of stored volume retrieved per month)."),
            ("When should I avoid S3 Intelligent-Tiering?", "Avoid Intelligent-Tiering for millions of tiny objects under 128 KB, because objects under 128 KB are not transitioned and monitoring fees ($0.0025 per 1,000 objects) can add overhead.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="s3Gb">Total Storage (GB)</label>
            <input id="s3Gb" type="number" class="input" value="5000" min="1" oninput="calcS3()" />
            <label class="lbl" for="s3Ret">Data Retrieved per Month (GB)</label>
            <input id="s3Ret" type="number" class="input" value="200" min="0" oninput="calcS3()" />
            <label class="lbl" for="s3Obj">Monitored Objects &gt;128 KB (in Thousands)</label>
            <input id="s3Obj" type="number" class="input" value="500" min="0" oninput="calcS3()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon S3 Cost Comparison (us-east-1)</div>
            <div id="s3Out" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcS3(){
          const gb = Math.max(0, Number(document.getElementById('s3Gb').value)||0);
          const ret = Math.max(0, Number(document.getElementById('s3Ret').value)||0);
          const objK = Math.max(0, Number(document.getElementById('s3Obj').value)||0);
          const std = gb * 0.023;
          const it = gb * 0.0125 + objK * 0.0025;
          const gir = gb * 0.004 + ret * 0.03;
          const minCost = Math.min(std, it, gir);
          const best = minCost === gir ? 'Glacier Instant Retrieval' : (minCost === it ? 'Intelligent-Tiering' : 'S3 Standard');
          document.getElementById('s3Out').innerHTML = `
            <div class="m-row"><span>S3 Standard ($0.023/GB · $0 retrieval)</span><strong>$${std.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>S3 Intelligent-Tiering (est. IA + monitoring)</span><strong>$${it.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>S3 Glacier Instant Retrieval ($0.004/GB + $0.03/GB ret)</span><strong>$${gir.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cheapest Storage Class</span><strong>${best} ($${minCost.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcS3);
        </script>
        """
    },
    {
        "slug": "aws-api-gateway-vs-alb-calculator",
        "short": "API GW vs ALB Calc",
        "title": "AWS API Gateway (HTTP vs REST) vs Application Load Balancer (ALB) Cost Calculator 2026",
        "desc": "Compare monthly costs of AWS API Gateway HTTP API ($1.00/M), REST API ($3.50/M), and Application Load Balancer ($16.43 base + LCUs) for any monthly API volume.",
        "badge": "AWS NETWORKING · FINOPS",
        "h1": "AWS API Gateway (HTTP vs REST) vs ALB Cost Calculator",
        "lead": "See the exact break-even point where switching from API Gateway REST API ($3.50/M) to HTTP API ($1.00/M) or ALB ($16.43/mo + LCU) saves thousands.",
        "cta_text": "Mastering AWS API Gateway vs ALB architectural trade-offs for SAA-C03?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-saa-c03/",
        "cta_btn": "Practice 15 Free SAA-C03 Questions →",
        "faqs": [
            ("When is AWS HTTP API better than REST API?", "HTTP API costs $1.00/M requests (71% cheaper than REST API's $3.50/M) and has lower latency — ideal unless you need API keys/usage plans, WAF, or built-in response caching."),
            ("When does an Application Load Balancer beat API Gateway on cost?", "ALB has a ~$16.43/mo idle base fee plus LCU charges, so it loses at low traffic (<15M reqs/mo vs HTTP API) but wins massively at high steady throughput (50M–500M+ reqs/mo).")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="apiM">Monthly API Requests (in Millions)</label>
            <input id="apiM" type="number" class="input" value="25" min="0.1" step="0.5" oninput="calcApi()" />
            <label class="lbl" for="apiLcu">Estimated Average ALB LCUs (1 LCU ≈ 1 GB/hr or 25 new conn/s)</label>
            <input id="apiLcu" type="number" class="input" value="2" min="1" step="1" oninput="calcApi()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly Cost Comparison (us-east-1)</div>
            <div id="apiOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcApi(){
          const m = Math.max(0, Number(document.getElementById('apiM').value)||0);
          const lcu = Math.max(1, Number(document.getElementById('apiLcu').value)||1);
          const httpApi = m * 1.00;
          const restApi = m * 3.50;
          const alb = 16.43 + lcu * 0.008 * 730;
          const minC = Math.min(httpApi, restApi, alb);
          const win = minC === httpApi ? 'API Gateway HTTP API' : (minC === alb ? 'Application Load Balancer (ALB)' : 'API Gateway REST API');
          document.getElementById('apiOut').innerHTML = `
            <div class="m-row"><span>API Gateway HTTP API ($1.00 / 1M reqs)</span><strong>$${httpApi.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>API Gateway REST API ($3.50 / 1M reqs)</span><strong>$${restApi.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Application Load Balancer ($16.43 + ${lcu} LCU)</span><strong>$${alb.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cheapest Routing Layer</span><strong>${win} ($${minC.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcApi);
        </script>
        """
    },
    {
        "slug": "aws-cloudwatch-logs-cost-calculator",
        "short": "CloudWatch Logs Calc",
        "title": "AWS CloudWatch Logs Cost Calculator (Standard vs Infrequent Access 2026)",
        "desc": "Calculate monthly AWS CloudWatch Logs ingestion ($0.50/GB Standard vs $0.25/GB Infrequent Access) and compressed storage costs ($0.03 vs $0.018/GB) in us-east-1.",
        "badge": "AWS OBSERVABILITY · FINOPS",
        "h1": "AWS CloudWatch Logs Cost Calculator",
        "lead": "See how switching high-volume Lambda, ECS, or VPC Flow Logs from Standard ($0.50/GB) to Infrequent Access ($0.25/GB) cuts CloudWatch bills by 50%.",
        "cta_text": "Want automated CloudWatch, EBS & NAT Gateway waste audits in VS Code?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard (Free CLI + MCP) →",
        "faqs": [
            ("How much cheaper is CloudWatch Logs Infrequent Access?", "Infrequent Access cuts log ingestion by 50% ($0.25/GB vs $0.50/GB in us-east-1) while preserving CloudWatch Logs Insights queries — ideal for debug and compliance logs that do not need real-time Metric Filters or Live Tail."),
            ("Why do forgotten CloudWatch Log Groups grow forever?", "By default AWS sets Log Group retention to Never Expire. Setting retention to 14 or 30 days prevents compounding monthly compressed storage fees.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="cwGb">Monthly Log Ingestion (GB / Month)</label>
            <input id="cwGb" type="number" class="input" value="500" min="1" oninput="calcCW()" />
            <label class="lbl" for="cwRet">Retention Period (Months Stored)</label>
            <input id="cwRet" type="number" class="input" value="6" min="1" max="120" oninput="calcCW()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly CloudWatch Logs Cost (us-east-1)</div>
            <div id="cwOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcCW(){
          const gb = Math.max(0, Number(document.getElementById('cwGb').value)||0);
          const mos = Math.max(1, Number(document.getElementById('cwRet').value)||1);
          const compGb = gb * mos * 0.15;
          const std = gb * 0.50 + compGb * 0.03;
          const ia = gb * 0.25 + compGb * 0.018;
          document.getElementById('cwOut').innerHTML = `
            <div class="m-row"><span>Standard Log Class ($0.50/GB ingest + $0.03/GB stored)</span><strong>$${std.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Infrequent Access ($0.25/GB ingest + $0.018/GB stored)</span><strong>$${ia.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Annual Savings with Infrequent Access</span><strong>$${((std-ia)*12).toFixed(2)} /yr</strong></div>
            <div class="m-note">Assumes AWS standard ~0.15x gzip compression ratio (${compGb.toFixed(1)} GB compressed stored).</div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcCW);
        </script>
        """
    },
    {
        "slug": "aws-aurora-serverless-vs-rds-calculator",
        "short": "Aurora v2 vs RDS Calc",
        "title": "AWS Aurora Serverless v2 (ACU) vs RDS PostgreSQL Cost Calculator 2026",
        "desc": "Compare monthly AWS Aurora Serverless v2 ($0.12/ACU-hr + scale-to-zero) against provisioned Amazon RDS PostgreSQL (Single-AZ & Multi-AZ) in us-east-1.",
        "badge": "AWS DATABASES · FINOPS",
        "h1": "AWS Aurora Serverless v2 vs RDS PostgreSQL Calculator",
        "lead": "Plug in your average ACU load, active hours/day, and storage GB to see whether Aurora Serverless v2 or fixed RDS PostgreSQL is cheaper.",
        "cta_text": "Studying Aurora Serverless v2 & RDS Multi-AZ for AWS SAA-C03 / DEA-C01?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-saa-c03/",
        "cta_btn": "Practice 15 Free SAA-C03 Questions →",
        "faqs": [
            ("How much does 1 Aurora Capacity Unit (ACU) cost?", "Aurora Serverless v2 costs $0.12 per ACU-hour in us-east-1 (~2 GiB RAM per ACU), billed per second with scale-to-zero auto-pause for idle dev/staging clusters."),
            ("When is provisioned RDS PostgreSQL cheaper than Aurora Serverless v2?", "For steady 24/7 workloads, provisioned RDS Graviton instances often beat Aurora Serverless v2, whereas spiky or part-time workloads save 40–80% on Serverless v2.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="auAcu">Average Active Aurora ACUs (0.5 to 128)</label>
            <input id="auAcu" type="number" class="input" value="2" min="0.5" step="0.5" oninput="calcAu()" />
            <label class="lbl" for="auHrs">Active Hours per Day (Scale-to-Zero when idle)</label>
            <input id="auHrs" type="number" class="input" value="10" min="1" max="24" oninput="calcAu()" />
            <label class="lbl" for="auGb">Database Storage (GB)</label>
            <input id="auGb" type="number" class="input" value="100" min="10" oninput="calcAu()" />
            <label class="lbl" for="rdsInst">Compare Against RDS PostgreSQL Instance</label>
            <select id="rdsInst" class="input" onchange="calcAu()">
              <option value="0.068,db.t3.medium (2 vCPU / 4 GB)">db.t3.medium ($0.068/hr Single-AZ)</option>
              <option value="0.26,db.r7g.large (2 vCPU / 16 GB)" selected>db.r7g.large Graviton ($0.26/hr Single-AZ)</option>
              <option value="0.52,db.r7g.xlarge (4 vCPU / 32 GB)">db.r7g.xlarge Graviton ($0.52/hr Single-AZ)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Database Cost Comparison (us-east-1)</div>
            <div id="auOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcAu(){
          const acu = Math.max(0.5, Number(document.getElementById('auAcu').value)||0.5);
          const hrs = Math.min(24, Math.max(1, Number(document.getElementById('auHrs').value)||10)) * 30;
          const gb = Math.max(10, Number(document.getElementById('auGb').value)||100);
          const [rdsHr, rdsName] = document.getElementById('rdsInst').value.split(',');
          const aurora = acu * hrs * 0.12 + gb * 0.10;
          const rdsSingle = Number(rdsHr) * 730 + gb * 0.115;
          const rdsMulti = Number(rdsHr) * 2 * 730 + gb * 0.23;
          const best = aurora < rdsSingle ? 'Aurora Serverless v2' : 'RDS Single-AZ';
          document.getElementById('auOut').innerHTML = `
            <div class="m-row"><span>Aurora Serverless v2 (${acu} ACU × ${hrs}h + ${gb}GB)</span><strong>$${aurora.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>RDS ${rdsName} (Single-AZ)</span><strong>$${rdsSingle.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>RDS ${rdsName} (Multi-AZ HA)</span><strong>$${rdsMulti.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cheapest Compute Option</span><strong>${best} (saves $${Math.abs(aurora-rdsMulti).toFixed(2)}/mo vs Multi-AZ)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAu);
        </script>
        """
    },
    {
        "slug": "aws-vpc-cidr-subnet-calculator",
        "short": "VPC CIDR Subnet Calc",
        "title": "AWS VPC CIDR Subnet Calculator (5 Reserved IPs & Terraform Multi-AZ)",
        "desc": "Calculate exact usable IP addresses in any AWS VPC subnet CIDR (/16 to /28) accounting for AWS's 5 reserved IPs (.0, .1, .2, .3, broadcast) and generate Terraform cidrsubnet() code.",
        "badge": "AWS NETWORKING · TERRAFORM",
        "h1": "AWS VPC CIDR & 5-Reserved-IP Subnet Calculator",
        "lead": "AWS reserves 5 IP addresses in every subnet (not 2 like standard networking). Calculate exact usable hosts and generate Multi-AZ Terraform cidrsubnet() blocks.",
        "cta_text": "Need production AWS/AI Agent templates or CloudCert Lab SAA-C03 prep?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=tool-cta&utm_campaign=vpc-cidr",
        "cta_btn": "Explore TuringTec Pro Kits ($19.99+) →",
        "faqs": [
            ("Why does AWS reserve 5 IP addresses per VPC subnet?", "AWS reserves .0 (network), .1 (VPC router), .2 (Amazon DNS), .3 (future use), and the last IP (broadcast). Formula: 2^(32 - prefix) - 5."),
            ("What is the smallest subnet CIDR allowed in an AWS VPC?", "AWS allows subnets from /16 down to /28 (16 total IPs minus 5 reserved = 11 usable IPs).")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="vpcBase">Base VPC CIDR Block</label>
            <input id="vpcBase" class="input" value="10.0.0.0/16" oninput="calcVPC()" />
            <label class="lbl" for="subMask">Subnet Prefix Length (/16 to /28)</label>
            <select id="subMask" class="input" onchange="calcVPC()">
              <option value="20">/20 (4,091 usable IPs)</option>
              <option value="22">/22 (1,019 usable IPs)</option>
              <option value="24" selected>/24 (251 usable IPs — Recommended)</option>
              <option value="25">/25 (123 usable IPs)</option>
              <option value="26">/26 (59 usable IPs)</option>
              <option value="27">/27 (27 usable IPs)</option>
              <option value="28">/28 (11 usable IPs — AWS Minimum)</option>
            </select>
            <label class="lbl" for="azCnt">Availability Zones (Public + Private Pairs)</label>
            <select id="azCnt" class="input" onchange="calcVPC()">
              <option value="2">2 AZs (4 Subnets)</option>
              <option value="3" selected>3 AZs (6 Subnets — Production HA)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">AWS Usable IPs &amp; Terraform cidrsubnet() Output</div>
            <div id="vpcStats" class="metrics-box" style="margin-bottom:0.8rem;"></div>
            <pre id="vpcTf" class="code-out"></pre>
          </div>
        </div>
        <script>
        function calcVPC(){
          const base = (document.getElementById('vpcBase').value || '10.0.0.0/16').trim();
          const vpcPrefix = Number((base.split('/')[1]) || 16);
          const mask = Number(document.getElementById('subMask').value) || 24;
          const azs = Number(document.getElementById('azCnt').value) || 3;
          const total = Math.pow(2, 32 - mask);
          const usable = Math.max(0, total - 5);
          const newbits = Math.max(0, mask - vpcPrefix);
          document.getElementById('vpcStats').innerHTML = `
            <div class="m-row"><span>Total IPs per /${mask} Subnet</span><strong>${total.toLocaleString()}</strong></div>
            <div class="m-row"><span>AWS Reserved IPs (.0, .1, .2, .3, broadcast)</span><strong>5</strong></div>
            <div class="m-row good"><span>Usable EC2 / ENI / RDS IPs per Subnet</span><strong>${usable.toLocaleString()}</strong></div>
          `;
          document.getElementById('vpcTf').textContent = `# Terraform Multi-AZ (${azs} AZs · /${mask} subnets)\nresource "aws_subnet" "public" {\n  count      = ${azs}\n  vpc_id     = aws_vpc.main.id\n  cidr_block = cidrsubnet("${base}", ${newbits}, count.index)\n}\n\nresource "aws_subnet" "private" {\n  count      = ${azs}\n  vpc_id     = aws_vpc.main.id\n  cidr_block = cidrsubnet("${base}", ${newbits}, count.index + ${azs})\n}`;
        }
        window.addEventListener('DOMContentLoaded', calcVPC);
        </script>
        """
    },
    {
        "slug": "aws-nat-gateway-vs-vpc-endpoint-calculator",
        "short": "NAT GW vs Endpoint Calc",
        "title": "AWS NAT Gateway vs Free VPC Gateway Endpoint Cost Calculator (us-east-1 2026)",
        "desc": "Calculate monthly AWS NAT Gateway costs ($0.045/hr + $0.045/GB) and see instant savings from routing S3 & DynamoDB traffic through $0.00 VPC Gateway Endpoints.",
        "badge": "AWS NETWORKING · FINOPS",
        "h1": "AWS NAT Gateway vs VPC Gateway Endpoint Calculator",
        "lead": "NAT Gateways charge $32.85/mo per AZ plus $0.045/GB processed — even for internal S3 and DynamoDB traffic. Calculate how much free VPC Gateway Endpoints save.",
        "cta_text": "Detect idle NAT Gateways & missing VPC Endpoints automatically in VS Code or CI/CD:",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard (Free CLI + MCP) →",
        "faqs": [
            ("How much does an AWS VPC Gateway Endpoint for S3 or DynamoDB cost?", "$0.00. VPC Gateway Endpoints have zero hourly fee and zero data processing charges, instantly eliminating NAT Gateway $0.045/GB fees for S3 and DynamoDB traffic."),
            ("What about VPC Interface Endpoints (PrivateLink) for ECR or CloudWatch?", "Interface Endpoints cost ~$0.01/hr per AZ (~$7.30/mo) + $0.01/GB — still 78% cheaper per GB than a NAT Gateway when traffic exceeds ~250 GB/mo.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="natCnt">Number of NAT Gateways (1 per AZ for HA)</label>
            <input id="natCnt" type="number" class="input" value="2" min="1" oninput="calcNat()" />
            <label class="lbl" for="natGb">Monthly S3 / DynamoDB Data via NAT (GB)</label>
            <input id="natGb" type="number" class="input" value="2000" min="0" oninput="calcNat()" />
            <label class="lbl" for="natOther">Other Public Internet Data via NAT (GB)</label>
            <input id="natOther" type="number" class="input" value="500" min="0" oninput="calcNat()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly NAT Gateway Cost &amp; Endpoint Savings</div>
            <div id="natOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcNat(){
          const n = Math.max(1, Number(document.getElementById('natCnt').value)||1);
          const s3gb = Math.max(0, Number(document.getElementById('natGb').value)||0);
          const oth = Math.max(0, Number(document.getElementById('natOther').value)||0);
          const base = n * 0.045 * 730;
          const totalNat = base + (s3gb + oth) * 0.045;
          const afterEp = base + oth * 0.045;
          const saveMo = s3gb * 0.045;
          document.getElementById('natOut').innerHTML = `
            <div class="m-row"><span>Current NAT Gateway Bill (${n} AZs + ${(s3gb+oth).toLocaleString()} GB)</span><strong>$${totalNat.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With Free S3/DynamoDB VPC Gateway Endpoints</span><strong>$${afterEp.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Annual Savings from Free Gateway Endpoints</span><strong>$${(saveMo*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcNat);
        </script>
        """
    },
    {
        "slug": "aws-sqs-sns-eventbridge-cost-calculator",
        "short": "SQS vs SNS vs EB Calc",
        "title": "AWS SQS (Standard vs FIFO) vs SNS vs EventBridge Cost Calculator 2026",
        "desc": "Compare monthly AWS messaging costs across SQS Standard ($0.40/M), SQS FIFO ($0.50/M), SNS ($0.50/M + free SQS/Lambda fan-out), and EventBridge custom events ($1.00/M) including 64KB chunking.",
        "badge": "AWS MESSAGING · SERVERLESS",
        "h1": "AWS SQS vs SNS vs EventBridge Cost Calculator",
        "lead": "Account for AWS's 64 KB billing chunk rule and compare SQS Standard, SQS FIFO, SNS fan-out, and EventBridge custom buses.",
        "cta_text": "Preparing for AWS DVA-C03 or SAA-C03 decoupling & event-driven questions?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-dva-c03/",
        "cta_btn": "Practice 15 Free DVA-C03 Scenarios →",
        "faqs": [
            ("How does the SQS / SNS 64 KB chunk rule affect billing?", "Every 64 KB chunk of a message counts as 1 billable request. A 256 KB message is billed as 4 requests; batching up to 10 small messages in SendMessageBatch cuts SQS request costs by up to 90%."),
            ("Does Amazon SNS charge for delivering messages to SQS or Lambda?", "No. SNS delivers messages to Amazon SQS queues and AWS Lambda functions at $0.00 delivery fee — you only pay the $0.50/M SNS publish fee plus standard SQS/Lambda usage.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="msgM">Monthly Messages / Events (in Millions)</label>
            <input id="msgM" type="number" class="input" value="20" min="0.1" step="1" oninput="calcMsg()" />
            <label class="lbl" for="msgKb">Average Payload Size (KB — billed in 64 KB chunks)</label>
            <input id="msgKb" type="number" class="input" value="16" min="1" max="1024" oninput="calcMsg()" />
            <label class="lbl" for="msgBatch">SQS Batch Size (1 to 10 messages/request)</label>
            <input id="msgBatch" type="number" class="input" value="1" min="1" max="10" oninput="calcMsg()" />
          </div>
          <div class="card">
            <div class="lbl">Monthly Messaging Cost Comparison (us-east-1)</div>
            <div id="msgOut" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcMsg(){
          const m = Math.max(0, Number(document.getElementById('msgM').value)||0);
          const kb = Math.max(1, Number(document.getElementById('msgKb').value)||1);
          const batch = Math.min(10, Math.max(1, Number(document.getElementById('msgBatch').value)||1));
          const chunks = Math.ceil(kb / 64);
          // SQS: Send + Receive + Delete = 3 actions per message (divided by batch)
          const sqsBillM = Math.max(0, (m * chunks * 3 / batch) - 1);
          const sqsStd = sqsBillM * 0.40;
          const sqsFifo = sqsBillM * 0.50;
          const snsPub = Math.max(0, (m * chunks) - 1) * 0.50;
          const ebCustom = m * chunks * 1.00;
          document.getElementById('msgOut').innerHTML = `
            <div class="m-row good"><span>SQS Standard (Send+Recv+Del · batch ${batch} · $0.40/M)</span><strong>$${sqsStd.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>SQS FIFO (Exactly-Once · $0.50/M)</span><strong>$${sqsFifo.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>SNS Publish (Free fan-out to SQS/Lambda · $0.50/M)</span><strong>$${snsPub.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>EventBridge Custom Bus ($1.00/M events)</span><strong>$${ebCustom.toFixed(2)} /mo</strong></div>
            <div class="m-note">Each ${kb} KB payload = ${chunks} billable 64 KB chunk(s). Includes 1M free-tier requests on SQS/SNS.</div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcMsg);
        </script>
        """
    },
    {
        "slug": "aws-ec2-savings-plan-spot-calculator",
        "short": "EC2 Savings & Spot Calc",
        "title": "AWS EC2 On-Demand vs Compute Savings Plans vs Spot Discount Calculator 2026",
        "desc": "Calculate monthly and annual AWS EC2 savings by splitting workloads across Compute Savings Plans (up to 66% off), Spot Instances (up to 90% off), and On-Demand.",
        "badge": "AWS COMPUTE · FINOPS",
        "h1": "AWS EC2 Savings Plans vs Spot Hybrid Calculator",
        "lead": "Model a hybrid FinOps compute strategy: lock steady baseline capacity with Compute Savings Plans and shift stateless workers to EC2 Spot.",
        "cta_text": "Want our production AWS AI SaaS Terraform + FinOps starter kits?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=tool-cta&utm_campaign=ec2-savings",
        "cta_btn": "Browse TuringTec Pro Kits ($19.99–$99) →",
        "faqs": [
            ("Do AWS Compute Savings Plans also cover Fargate and Lambda?", "Yes. Compute Savings Plans automatically apply across EC2 (any family, size, OS, region), AWS Fargate, and AWS Lambda for up to 66% off On-Demand."),
            ("How much warning does AWS give before reclaiming a Spot Instance?", "AWS sends a 2-minute Spot Instance interruption notice via EventBridge and instance metadata, making Spot ideal for stateless workers, batch jobs, and CI/CD runners.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ec2Base">Current Monthly EC2 On-Demand Spend ($ USD)</label>
            <input id="ec2Base" type="number" class="input" value="2500" min="10" oninput="calcEC2()" />
            <label class="lbl" for="spPct">% Covered by Compute Savings Plan (~45% avg 1yr / 66% 3yr): <span id="spLbl">60%</span></label>
            <input id="spPct" type="range" min="0" max="100" value="60" oninput="document.getElementById('spLbl').textContent=this.value+'%'; calcEC2();" />
            <label class="lbl" for="spotPct">% Shifted to EC2 Spot (~75% avg discount): <span id="spotLbl">25%</span></label>
            <input id="spotPct" type="range" min="0" max="100" value="25" oninput="document.getElementById('spotLbl').textContent=this.value+'%'; calcEC2();" />
          </div>
          <div class="card">
            <div class="lbl">Optimized Hybrid Compute Projection</div>
            <div id="ec2Out" class="metrics-box"></div>
          </div>
        </div>
        <script>
        function calcEC2(){
          const base = Math.max(0, Number(document.getElementById('ec2Base').value)||0);
          let sp = Number(document.getElementById('spPct').value)||0;
          let spot = Number(document.getElementById('spotPct').value)||0;
          if (sp + spot > 100) spot = 100 - sp;
          const od = 100 - sp - spot;
          const spCost = base * (sp/100) * 0.55;
          const spotCost = base * (spot/100) * 0.25;
          const odCost = base * (od/100);
          const total = spCost + spotCost + odCost;
          const saveMo = base - total;
          document.getElementById('ec2Out').innerHTML = `
            <div class="m-row"><span>Baseline 100% On-Demand</span><strong>$${base.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Hybrid (${sp}% Savings Plan · ${spot}% Spot · ${od}% On-Demand)</span><strong>$${total.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Estimated Monthly Savings (${base ? Math.round(saveMo/base*100) : 0}% off)</span><strong>$${saveMo.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Estimated Annual FinOps Savings</span><strong>$${(saveMo*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEC2);
        </script>
        """
    },
    {
        "slug": "aws-ebs-gp2-vs-gp3-vs-io2-calculator",
        "short": "EBS gp2 vs gp3 vs io2",
        "title": "AWS EBS gp2 vs gp3 vs io2 Cost & IOPS Calculator (2026 Free FinOps Tool)",
        "desc": "Compare monthly AWS EBS storage, provisioned IOPS, and throughput costs across gp2 ($0.10/GB), gp3 ($0.08/GB with 3,000 free IOPS & 125 MB/s), and io2 ($0.125/GB + $0.065/IOPS) in us-east-1.",
        "badge": "AWS STORAGE FINOPS · ZERO SIGNUP",
        "h1": "AWS EBS gp2 vs gp3 vs io2 Cost Calculator",
        "lead": "Calculate your instant 20%+ EBS savings by migrating legacy gp2 volumes to gp3, or compare high-IOPS gp3 vs io2 Provisioned IOPS SSD.",
        "cta_text": "Want to auto-detect legacy gp2 & unattached EBS volumes in Terraform/AWS?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much cheaper is AWS EBS gp3 than gp2 in 2026?", "In us-east-1, gp3 storage costs $0.08/GB-month vs $0.10/GB-month for gp2 (a flat 20% storage discount) and includes 3,000 IOPS and 125 MB/s throughput free regardless of volume size."),
            ("Can I migrate EBS gp2 to gp3 without downtime?", "Yes. AWS Elastic Volumes lets you modify a live gp2 volume to gp3 online via console, CLI (aws ec2 modify-volume --volume-type gp3), or Terraform with zero instance downtime."),
            ("When should I choose EBS io2 over gp3?", "Use gp3 up to 16,000 IOPS and 1,000 MB/s. Choose io2 only when you need >16,000 IOPS, sub-millisecond latency, Multi-Attach, or 99.999% durability for mission-critical databases.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ebsGb">Total Volume Size (GB)</label>
            <input id="ebsGb" type="number" class="input" value="1000" min="1" oninput="calcEBS()">
            <label class="lbl" for="ebsIops">Required IOPS (up to 64,000)</label>
            <input id="ebsIops" type="number" class="input" value="4000" min="100" oninput="calcEBS()">
            <label class="lbl" for="ebsThru">Required Throughput (MB/s, up to 1,000)</label>
            <input id="ebsThru" type="number" class="input" value="250" min="125" oninput="calcEBS()">
            <label class="lbl" for="ebsVols">Number of Volumes</label>
            <input id="ebsVols" type="number" class="input" value="10" min="1" oninput="calcEBS()">
          </div>
          <div class="card">
            <div class="lbl">Monthly AWS EBS Cost Breakdown (us-east-1)</div>
            <div id="ebsOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEBS(){
          const gb = Math.max(1, Number(document.getElementById('ebsGb').value)||0);
          const iops = Math.max(100, Number(document.getElementById('ebsIops').value)||0);
          const thru = Math.max(125, Number(document.getElementById('ebsThru').value)||0);
          const vols = Math.max(1, Number(document.getElementById('ebsVols').value)||1);
          const gp2EffectiveGb = Math.max(gb, Math.ceil(iops / 3));
          const gp2 = gp2EffectiveGb * 0.10 * vols;
          const gp3Storage = gb * 0.08;
          const gp3Iops = Math.max(0, Math.min(iops, 16000) - 3000) * 0.005;
          const gp3Thru = Math.max(0, Math.min(thru, 1000) - 125) * 0.04;
          const gp3 = (gp3Storage + gp3Iops + gp3Thru) * vols;
          const io2 = (gb * 0.125 + iops * 0.065) * vols;
          const save = gp2 - gp3;
          const pct = gp2 ? Math.round((save / gp2) * 100) : 0;
          const gp3Warn = iops > 16000 ? ' (capped at 16k IOPS — use io2)' : '';
          document.getElementById('ebsOut').innerHTML = `
            <div class="m-row"><span>EBS gp2 (needs ${gp2EffectiveGb} GB/vol for ${iops} IOPS)</span><strong>$${gp2.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>EBS gp3 (3,000 IOPS + 125 MB/s free/vol)${gp3Warn}</span><strong>$${gp3.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>EBS io2 Provisioned IOPS (99.999% durability)</span><strong>$${io2.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>gp2 → gp3 Savings (${pct}% off · $${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEBS);
        </script>
        """
    },
    {
        "slug": "aws-cloudfront-vs-s3-egress-calculator",
        "short": "CloudFront vs S3 Egress",
        "title": "AWS CloudFront vs S3 Direct Data Transfer Egress Calculator (Free 2026 Tool)",
        "desc": "Compare serving files directly from Amazon S3 ($0.09/GB egress) vs placing Amazon CloudFront in front (1 TB/mo + 10M requests Always-Free + $0 S3 origin fetch).",
        "badge": "AWS CDN & EGRESS FINOPS",
        "h1": "AWS CloudFront vs S3 Direct Egress Calculator",
        "lead": "Stop paying $0.09/GB for S3 internet egress: see how CloudFront's 1 TB/month Always-Free tier and $0 S3 origin transfer cut monthly AWS bandwidth bills.",
        "cta_text": "Want automated AWS architecture & FinOps exam prep (SAA-C03 / SAP-C02)?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/",
        "cta_btn": "Practice Free on CloudCert Lab →",
        "faqs": [
            ("Is Amazon CloudFront really cheaper than serving directly from S3?", "Yes. CloudFront includes 1 TB of data transfer out and 10 million HTTP/HTTPS requests free every month forever, charges $0.00 for S3-to-CloudFront origin fetches, and costs $0.085/GB after 1 TB vs S3's $0.09/GB."),
            ("Does S3 charge data transfer to CloudFront?", "No. Data transfer from Amazon S3 (or any AWS origin like ALB/EC2) to Amazon CloudFront is $0.00/GB."),
            ("What if I serve >10 TB per month?", "CloudFront volume tiers drop to $0.080/GB (10–50 TB) and $0.060/GB (50–150 TB), plus you can lock in up to 30% extra savings with a CloudFront Security Savings Bundle.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="cfGb">Monthly Internet Egress (GB)</label>
            <input id="cfGb" type="number" class="input" value="2500" min="1" oninput="calcCF()">
            <label class="lbl" for="cfReq">Monthly HTTP/HTTPS Requests (Millions)</label>
            <input id="cfReq" type="number" class="input" value="25" min="0" oninput="calcCF()">
            <label class="lbl" for="cfHit">Expected Cache Hit Ratio (%)</label>
            <input id="cfHit" type="number" class="input" value="85" min="0" max="100" oninput="calcCF()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Egress Cost Comparison (US/Europe)</div>
            <div id="cfOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcCF(){
          const gb = Math.max(0, Number(document.getElementById('cfGb').value)||0);
          const reqM = Math.max(0, Number(document.getElementById('cfReq').value)||0);
          const hit = Math.min(100, Math.max(0, Number(document.getElementById('cfHit').value)||0));
          const s3BillableGb = Math.max(0, gb - 100);
          const s3Egress = s3BillableGb * 0.09;
          const s3Gets = reqM * 0.40;
          const s3Total = s3Egress + s3Gets;
          const cfBillableGb = Math.max(0, gb - 1024);
          const cfEgress = cfBillableGb * 0.085;
          const cfBillableReqM = Math.max(0, reqM - 10);
          const cfReqCost = cfBillableReqM * 1.00;
          const originGets = reqM * (1 - hit/100) * 0.40;
          const cfTotal = cfEgress + cfReqCost + originGets;
          const save = s3Total - cfTotal;
          document.getElementById('cfOut').innerHTML = `
            <div class="m-row"><span>Amazon S3 Direct (100 GB free · $0.09/GB + GETs)</span><strong>$${s3Total.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>CloudFront + S3 Origin (1 TB + 10M req Always-Free · $0 origin transfer)</span><strong>$${cfTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save >= 0 ? 'good' : ''}"><span>Monthly Net Savings with CloudFront</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annualized Bandwidth Savings</span><strong>$${(save*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcCF);
        </script>
        """
    },
    {
        "slug": "aws-step-functions-standard-vs-express-calculator",
        "short": "Step Functions Standard vs Express",
        "title": "AWS Step Functions Standard vs Express Workflows Cost Calculator (2026)",
        "desc": "Compare AWS Step Functions Standard Workflows ($25/M state transitions) vs Express Workflows ($1/M requests + $0.00001667/GB-s) to cut serverless orchestration bills by up to 99%.",
        "badge": "AWS SERVERLESS FINOPS",
        "h1": "AWS Step Functions Standard vs Express Calculator",
        "lead": "High-volume Step Functions Standard workflows can quickly become your #1 serverless bill. Compare Standard vs Express Workflows for your exact execution volume and duration.",
        "cta_text": "Want an AWS Serverless + Bedrock AI Starter Kit ready to deploy?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Clone AWS AI SaaS Starter (MIT Free) →",
        "faqs": [
            ("Why is Step Functions Express so much cheaper than Standard?", "Standard Workflows bill $25.00 per million state transitions (a 10-step workflow = 10 transitions per run). Express Workflows bill $1.00 per million executions plus $0.00001667/GB-second duration, saving 80%–99% for short high-volume flows."),
            ("What are the limits of Express Workflows?", "Express Workflows run for a maximum of 5 minutes (vs 1 year for Standard), use at-least-once execution (asynchronous) or at-most-once (synchronous), and do not support native .sync/.waitForTaskToken callbacks."),
            ("When should I stick with Standard Workflows?", "Use Standard Workflows for long-running human approvals, payment sagas requiring exactly-once guarantees, or low-volume ETL pipelines under 50,000 executions/month.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="sfExec">Monthly Workflow Executions (Thousands)</label>
            <input id="sfExec" type="number" class="input" value="1000" min="1" oninput="calcSF()">
            <label class="lbl" for="sfSteps">State Transitions per Execution</label>
            <input id="sfSteps" type="number" class="input" value="12" min="1" oninput="calcSF()">
            <label class="lbl" for="sfDur">Average Execution Duration (ms, max 300,000 for Express)</label>
            <input id="sfDur" type="number" class="input" value="800" min="100" oninput="calcSF()">
            <label class="lbl" for="sfMem">Express Memory Allocation (MB)</label>
            <select id="sfMem" class="input" onchange="calcSF()">
              <option value="64" selected>64 MB (default for most payloads)</option>
              <option value="128">128 MB</option>
              <option value="256">256 MB</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Orchestration Cost (us-east-1)</div>
            <div id="sfOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSF(){
          const execK = Math.max(0, Number(document.getElementById('sfExec').value)||0);
          const steps = Math.max(1, Number(document.getElementById('sfSteps').value)||1);
          const durMs = Math.max(100, Number(document.getElementById('sfDur').value)||100);
          const memMb = Number(document.getElementById('sfMem').value)||64;
          const execs = execK * 1000;
          const transitions = execs * steps;
          const stdCost = Math.max(0, transitions - 4000) / 1e6 * 25.0;
          const durBillSec = Math.ceil(durMs / 100) * 0.1;
          const gbSec = execs * durBillSec * (memMb / 1024);
          const expReq = (execs / 1e6) * 1.0;
          const expDur = gbSec * 0.00001667;
          const expCost = expReq + expDur;
          const save = stdCost - expCost;
          const pct = stdCost ? Math.round((save / stdCost) * 100) : 0;
          const winner = durMs > 300000 ? 'Standard required (>5 min duration)' : (expCost < stdCost ? 'Express Workflows' : 'Standard Workflows');
          document.getElementById('sfOut').innerHTML = `
            <div class="m-row"><span>Standard Workflows (${(transitions/1e6).toFixed(2)}M transitions)</span><strong>$${stdCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Express Workflows ($1/M req + ${gbSec.toFixed(0)} GB-s)</span><strong>$${expCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Winner: ${winner}</span><strong>${save >= 0 ? 'Save ' + pct + '% ($' + save.toFixed(2) + '/mo)' : 'Standard cheaper'}</strong></div>
            <div class="m-row"><span>Annualized Orchestration Savings</span><strong>$${Math.max(0, save*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSF);
        </script>
        """
    },
    {
        "slug": "aws-eks-vs-ecs-fargate-cost-calculator",
        "short": "EKS vs ECS Fargate",
        "title": "AWS EKS vs ECS Fargate Cost Calculator — Control Plane & Extended Support (2026)",
        "desc": "Compare Amazon EKS ($0.10/hr Standard or $0.60/hr Extended Support control plane per cluster) vs Amazon ECS ($0.00/hr control plane) running identical Fargate vCPU & RAM workloads.",
        "badge": "AWS CONTAINERS FINOPS · 2026",
        "h1": "AWS EKS vs ECS Fargate Cost Calculator",
        "lead": "See how much Kubernetes control plane overhead ($73/mo Standard or $438/mo Extended Support per cluster) adds to your multi-environment AWS bill compared to ECS on Fargate ($0 control plane).",
        "cta_text": "Want a production Terraform ECS Fargate ARM64 Graviton + Bedrock AI starter?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Clone AWS AI SaaS Starter (MIT Free) →",
        "faqs": [
            ("How much does the Amazon EKS control plane cost vs ECS in 2026?", "Amazon ECS charges $0.00/hour for the control plane. Amazon EKS charges $0.10/hour (~$73/month) per cluster under Standard Support, and $0.60/hour (~$438/month) per cluster under Extended Support for older Kubernetes versions."),
            ("Is AWS Fargate compute pricing different between EKS and ECS?", "No. Fargate bills identically per vCPU-hour and GB-hour of memory on both ECS and EKS. The fixed monthly difference comes from the EKS control plane fee multiplied by your number of clusters (dev/stage/prod)."),
            ("When should I pay for EKS Extended Support ($0.60/hr)?", "Only temporarily while upgrading a legacy cluster. Running 3 clusters (dev, staging, prod) on EKS Extended Support costs $1,314/month ($15,768/year) just for control planes before a single pod runs.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ekClusters">Number of Clusters (e.g. dev, stage, prod)</label>
            <input id="ekClusters" type="number" class="input" value="3" min="1" oninput="calcEKS()">
            <label class="lbl" for="ekSupport">EKS Kubernetes Support Tier</label>
            <select id="ekSupport" class="input" onchange="calcEKS()">
              <option value="0.10" selected>Standard Support ($0.10/hr · ~$73/mo per cluster)</option>
              <option value="0.60">Extended Support ($0.60/hr · ~$438/mo per cluster — 6x penalty)</option>
            </select>
            <label class="lbl" for="ekVcpu">Total Running Fargate vCPUs (across all clusters)</label>
            <input id="ekVcpu" type="number" class="input" value="8" min="0.25" step="0.25" oninput="calcEKS()">
            <label class="lbl" for="ekMem">Total Running Fargate Memory (GB)</label>
            <input id="ekMem" type="number" class="input" value="16" min="0.5" step="0.5" oninput="calcEKS()">
            <label class="lbl" for="ekArch">Fargate CPU Architecture</label>
            <select id="ekArch" class="input" onchange="calcEKS()">
              <option value="arm64" selected>ARM64 Graviton (~20% cheaper)</option>
              <option value="x86">x86_64 Linux</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Container Orchestration Cost (us-east-1 · 730 hrs)</div>
            <div id="eksOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEKS(){
          const clusters = Math.max(1, Number(document.getElementById('ekClusters').value)||1);
          const cpRate = Number(document.getElementById('ekSupport').value)||0.10;
          const vcpu = Math.max(0, Number(document.getElementById('ekVcpu').value)||0);
          const mem = Math.max(0, Number(document.getElementById('ekMem').value)||0);
          const arm = document.getElementById('ekArch').value === 'arm64';
          const vcpuHr = arm ? 0.03238 : 0.04048;
          const memHr = arm ? 0.00356 : 0.004445;
          const fargateCompute = (vcpu * vcpuHr + mem * memHr) * 730;
          const eksCP = clusters * cpRate * 730;
          const eksTotal = eksCP + fargateCompute;
          const ecsTotal = fargateCompute;
          const save = eksTotal - ecsTotal;
          const pct = eksTotal ? Math.round((save / eksTotal) * 100) : 0;
          document.getElementById('eksOut').innerHTML = `
            <div class="m-row"><span>EKS + Fargate (${clusters} clusters CP $${eksCP.toFixed(2)} + Compute $${fargateCompute.toFixed(2)})</span><strong>$${eksTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>ECS + Fargate ($0.00 Control Plane + identical Compute)</span><strong>$${ecsTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Control Plane Savings with ECS (${pct}% off)</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annualized Control Plane Overhead Avoided</span><strong>$${(save*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEKS);
        </script>
        """
    },
    {
        "slug": "aws-secrets-manager-vs-ssm-parameter-store-calculator",
        "short": "Secrets Manager vs SSM",
        "title": "AWS Secrets Manager vs SSM Parameter Store vs KMS Cost Calculator (2026)",
        "desc": "Compare AWS Secrets Manager ($0.40/secret/mo + $0.05/10k API calls) vs SSM Parameter Store Standard ($0.00/mo up to 10k SecureString) & Advanced ($0.05/param/mo) plus KMS CMK fees.",
        "badge": "AWS SECURITY & FINOPS",
        "h1": "AWS Secrets Manager vs SSM Parameter Store Calculator",
        "lead": "Stop overpaying $0.40/month per static API key or environment variable. Calculate exact monthly savings by moving non-rotating secrets to SSM Parameter Store Standard SecureString ($0/mo).",
        "cta_text": "Want automated AWS security & FinOps checks in CI/CD & VS Code?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much does AWS Secrets Manager cost compared to SSM Parameter Store?", "AWS Secrets Manager costs $0.40 per secret per month plus $0.05 per 10,000 API calls. SSM Parameter Store Standard SecureString is $0.00/month for up to 10,000 parameters per region."),
            ("Is SSM Parameter Store Standard SecureString encrypted?", "Yes. SecureString parameters are encrypted at rest with AWS KMS (using the free AWS-managed alias/aws/ssm key or a $1.00/month Customer Managed Key)."),
            ("When is AWS Secrets Manager worth the $0.40/secret fee?", "Use Secrets Manager for RDS/Aurora/Redshift database credentials that require native automated rotation, cross-account sharing, or multi-region replication.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="smCount">Total Secrets / Config Parameters</label>
            <input id="smCount" type="number" class="input" value="250" min="1" oninput="calcSecrets()">
            <label class="lbl" for="smCalls">Monthly Secret Fetch API Calls (Thousands)</label>
            <input id="smCalls" type="number" class="input" value="5000" min="0" oninput="calcSecrets()">
            <label class="lbl" for="smKms">Customer Managed KMS Keys (CMKs at $1/key/mo)</label>
            <input id="smKms" type="number" class="input" value="1" min="0" oninput="calcSecrets()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Secrets Storage &amp; API Cost (us-east-1)</div>
            <div id="smOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSecrets(){
          const count = Math.max(0, Number(document.getElementById('smCount').value)||0);
          const callsK = Math.max(0, Number(document.getElementById('smCalls').value)||0);
          const cmks = Math.max(0, Number(document.getElementById('smKms').value)||0);
          const calls = callsK * 1000;
          const kmsFee = cmks * 1.00 + Math.max(0, calls - 20000) / 10000 * 0.03;
          const smTotal = count * 0.40 + (calls / 10000) * 0.05 + cmks * 1.00;
          const ssmStd = count <= 10000 ? kmsFee : (count * 0.05 + (calls / 10000) * 0.05 + kmsFee);
          const ssmAdv = count * 0.05 + (calls / 10000) * 0.05 + kmsFee;
          const save = smTotal - ssmStd;
          const pct = smTotal ? Math.round((save / smTotal) * 100) : 0;
          document.getElementById('smOut').innerHTML = `
            <div class="m-row"><span>AWS Secrets Manager ($0.40/secret + $0.05/10k calls)</span><strong>$${smTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>SSM Parameter Store Standard SecureString (${count <= 10000 ? '$0 storage' : '>10k needs Advanced'})</span><strong>$${ssmStd.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>SSM Parameter Store Advanced ($0.05/param + API + KMS)</span><strong>$${ssmAdv.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings Moving to SSM Standard (${pct}% off · $${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSecrets);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-rag-vector-store-cost-calculator",
        "short": "Bedrock RAG Vector Store",
        "title": "Amazon Bedrock Knowledge Bases Vector Store Cost Calculator (OpenSearch vs S3 Vectors vs Aurora pgvector)",
        "desc": "Compare monthly AWS RAG vector database costs for Amazon Bedrock Knowledge Bases: OpenSearch Serverless OCUs vs Amazon S3 Vectors (up to 90% cheaper) vs Aurora PostgreSQL pgvector.",
        "badge": "AI / RAG FINOPS · 2026",
        "h1": "Amazon Bedrock RAG Vector Store Cost Calculator",
        "lead": "Bedrock Knowledge Bases charges $0 for orchestration — your vector store is 90% of the bill. Compare OpenSearch Serverless OCUs, Amazon S3 Vectors, and Aurora PostgreSQL pgvector before deploying RAG.",
        "cta_text": "Want production AI Agents & RAG deployed on your own infrastructure?",
        "cta_link": "https://turingagentes.com/?utm_source=aws-cloud-tools&utm_medium=bedrock-rag-calc",
        "cta_btn": "Explore Live AI Agents (TuringAgentes.com) →",
        "faqs": [
            ("Why is OpenSearch Serverless expensive for small Bedrock Knowledge Bases?", "Production OpenSearch Serverless collections with redundancy historically required a 2-OCU minimum (~$350/month even idle). Even with newer scale-to-zero dev tiers, steady OCU usage scales quickly compared to S3 Vectors."),
            ("How much cheaper is Amazon S3 Vectors for RAG?", "Amazon S3 Vectors eliminates always-on compute nodes and bills strictly for vector storage and similarity queries, delivering up to 90% lower monthly costs for sporadic or massive-scale vector indexes."),
            ("When should I use Aurora PostgreSQL with pgvector instead?", "If your SaaS app already runs on Aurora PostgreSQL, enabling pgvector adds $0 incremental compute overhead and lets you combine relational SQL WHERE filters with semantic vector search in one ACID transaction.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ragVecs">Total Vector Embeddings (Millions · 1536-dim)</label>
            <input id="ragVecs" type="number" class="input" value="2" min="0.1" step="0.1" oninput="calcRAG()">
            <label class="lbl" for="ragQ">Monthly RAG Similarity Queries (Thousands)</label>
            <input id="ragQ" type="number" class="input" value="200" min="1" oninput="calcRAG()">
            <label class="lbl" for="ragOcu">OpenSearch Serverless Active OCUs (2 = Prod HA min)</label>
            <input id="ragOcu" type="number" class="input" value="2" min="0.5" step="0.5" oninput="calcRAG()">
            <label class="lbl" for="ragPg">Already Running Aurora PostgreSQL?</label>
            <select id="ragPg" class="input" onchange="calcRAG()">
              <option value="no" selected>No — Dedicated Aurora Serverless v2 (min 1 ACU avg)</option>
              <option value="yes">Yes — Reuse existing Aurora PostgreSQL cluster ($0 extra compute)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Estimated Monthly Vector Store Cost (us-east-1)</div>
            <div id="ragOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcRAG(){
          const vecM = Math.max(0.1, Number(document.getElementById('ragVecs').value)||0.1);
          const qK = Math.max(0, Number(document.getElementById('ragQ').value)||0);
          const ocu = Math.max(0.5, Number(document.getElementById('ragOcu').value)||2);
          const reusePg = document.getElementById('ragPg').value === 'yes';
          const vecGb = vecM * 6.2; // ~6.2 GB per 1M 1536-dim float32 vectors + metadata
          const aoss = ocu * 0.24 * 730 + vecGb * 0.024;
          const s3v = vecGb * 0.06 + (qK / 1000) * 2.50 + vecM * 0.20;
          const aurora = reusePg ? (vecGb * 0.10) : (1.0 * 0.12 * 730 + vecGb * 0.10);
          const cheapest = Math.min(aoss, s3v, aurora);
          const saveVsAoss = aoss - cheapest;
          document.getElementById('ragOut').innerHTML = `
            <div class="m-row"><span>OpenSearch Serverless (${ocu} OCUs · ${vecGb.toFixed(1)} GB)</span><strong>$${aoss.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Amazon S3 Vectors (Serverless · Zero Idle Compute)</span><strong>$${s3v.toFixed(2)} /mo</strong></div>
            <div class="m-row ${reusePg ? 'good' : ''}"><span>Aurora PostgreSQL pgvector (${reusePg ? 'Shared Cluster' : 'Dedicated 1 ACU'})</span><strong>$${aurora.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Max Savings vs OpenSearch Serverless ($${(saveVsAoss*12).toFixed(0)}/yr)</span><strong>$${saveVsAoss.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcRAG);
        </script>
        """
    },
    {
        "slug": "aws-elasticache-valkey-vs-redis-calculator",
        "short": "ElastiCache Valkey vs Redis",
        "title": "AWS ElastiCache Valkey vs Redis OSS Cost Calculator (Node & Serverless 2026)",
        "desc": "Calculate your 20% node savings and 33%+ serverless savings migrating Amazon ElastiCache from Redis OSS ($0.125/GB-hr, 1 GB min ~$91/mo) to Valkey ($0.084/GB-hr, 100 MB min ~$6/mo).",
        "badge": "AWS CACHING FINOPS · 2026",
        "h1": "AWS ElastiCache Valkey vs Redis OSS Calculator",
        "lead": "Migrating from ElastiCache Redis OSS to Valkey is a drop-in upgrade that cuts node bills by 20%, serverless storage by 33%, and drops the idle serverless floor from ~$91/mo (1 GB min) to ~$6/mo (100 MB min).",
        "cta_text": "Want automated AWS FinOps detection for legacy Redis & idle caches?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much cheaper is Amazon ElastiCache for Valkey than Redis OSS?", "Provisioned Valkey nodes are 20% cheaper than identical Redis OSS nodes. Serverless Valkey is ~33% cheaper per GB-hour ($0.084 vs $0.125) and lowers the minimum storage floor from 1 GB (~$91/mo) to 100 MB (~$6/mo)."),
            ("Does migrating ElastiCache Redis OSS to Valkey require code changes?", "No for standard Redis data structures and Pub/Sub. Valkey is a drop-in open-source compatible engine that supports online in-place upgrades from Redis OSS 7.1 and earlier."),
            ("What is the Redis OSS Extended Support penalty on AWS?", "Legacy Redis OSS 4 and 5 versions incur an 80%+ Extended Support surcharge on top of standard On-Demand node rates. Upgrading to Valkey eliminates Extended Support fees completely.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ecMode">ElastiCache Deployment Mode</label>
            <select id="ecMode" class="input" onchange="calcValkey()">
              <option value="serverless" selected>Serverless (GB-hr storage + ECPUs)</option>
              <option value="nodes">Provisioned Nodes (On-Demand Monthly Spend)</option>
            </select>
            <label class="lbl" for="ecGb">Average Cached Data Size (GB · Serverless)</label>
            <input id="ecGb" type="number" class="input" value="0.5" min="0.1" step="0.1" oninput="calcValkey()">
            <label class="lbl" for="ecEcpu">Monthly Requests / ECPUs (Millions · Serverless)</label>
            <input id="ecEcpu" type="number" class="input" value="50" min="0" oninput="calcValkey()">
            <label class="lbl" for="ecNodeSpend">Current Redis OSS Node Monthly Bill ($ · Node Mode)</label>
            <input id="ecNodeSpend" type="number" class="input" value="600" min="0" oninput="calcValkey()">
          </div>
          <div class="card">
            <div class="lbl">Monthly ElastiCache Cost Comparison (us-east-1)</div>
            <div id="ecOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcValkey(){
          const mode = document.getElementById('ecMode').value;
          const gb = Math.max(0.1, Number(document.getElementById('ecGb').value)||0.1);
          const ecpuM = Math.max(0, Number(document.getElementById('ecEcpu').value)||0);
          const nodeSpend = Math.max(0, Number(document.getElementById('ecNodeSpend').value)||0);
          let redis, valkey, labelR, labelV;
          if (mode === 'serverless') {
            const redisGb = Math.max(1.0, gb);
            const valkeyGb = Math.max(0.1, gb);
            redis = redisGb * 0.125 * 730 + ecpuM * 0.0034;
            valkey = valkeyGb * 0.084 * 730 + ecpuM * 0.0023;
            labelR = `Redis OSS Serverless (min 1 GB → ${redisGb.toFixed(1)} GB billed)`;
            labelV = `Valkey Serverless (min 0.1 GB → ${valkeyGb.toFixed(1)} GB billed)`;
          } else {
            redis = nodeSpend;
            valkey = nodeSpend * 0.80;
            labelR = 'ElastiCache Redis OSS Provisioned Nodes';
            labelV = 'ElastiCache for Valkey Nodes (20% instant discount)';
          }
          const save = redis - valkey;
          const pct = redis ? Math.round((save / redis) * 100) : 0;
          document.getElementById('ecOut').innerHTML = `
            <div class="m-row"><span>${labelR}</span><strong>$${redis.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>${labelV}</span><strong>$${valkey.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings Migrating to Valkey (${pct}% off)</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annualized Caching Savings</span><strong>$${(save*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcValkey);
        </script>
        """
    },
    {
        "slug": "aws-transit-gateway-vs-vpc-peering-calculator",
        "short": "Transit Gateway vs VPC Peering",
        "title": "AWS Transit Gateway vs VPC Peering Cost & Mesh Calculator (2026)",
        "desc": "Compare AWS Transit Gateway ($0.05/hr attachment = $36.50/mo + $0.02/GB processing) vs VPC Peering ($0/hr, $0/GB same-AZ, $0.01/GB cross-AZ) and see full-mesh connection counts.",
        "badge": "AWS NETWORKING FINOPS",
        "h1": "AWS Transit Gateway vs VPC Peering Calculator",
        "lead": "Calculate whether hub-and-spoke Transit Gateway ($36.50/mo per VPC + $0.02/GB) is worth the operational simplicity vs zero-hourly-fee VPC Peering.",
        "cta_text": "Studying AWS Networking for SAA-C03 or ANS-C01?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/",
        "cta_btn": "Practice Free on CloudCert Lab →",
        "faqs": [
            ("How much does AWS Transit Gateway cost per VPC?", "In us-east-1, each VPC attachment costs $0.05/hour (~$36.50/month) plus $0.02 per GB of data processed through the Transit Gateway."),
            ("Is VPC Peering free within the same Availability Zone?", "Yes. VPC Peering has $0.00 hourly attachment fees and $0.00/GB data transfer within the same Availability Zone (even across AWS accounts). Cross-AZ peering traffic costs $0.01/GB each direction."),
            ("How many VPC Peering links are needed for a full mesh?", "A full mesh of N VPCs requires N*(N-1)/2 peering connections (e.g., 10 VPCs = 45 peering links vs only 10 attachments on a Transit Gateway).")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="tgVpcs">Number of Connected VPCs</label>
            <input id="tgVpcs" type="number" class="input" value="6" min="2" oninput="calcTGW()">
            <label class="lbl" for="tgGb">Monthly Inter-VPC Traffic (GB)</label>
            <input id="tgGb" type="number" class="input" value="5000" min="0" oninput="calcTGW()">
            <label class="lbl" for="tgCrossAz">Percentage of Traffic Crossing Availability Zones (%)</label>
            <input id="tgCrossAz" type="number" class="input" value="50" min="0" max="100" oninput="calcTGW()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Inter-VPC Networking Cost (us-east-1)</div>
            <div id="tgOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcTGW(){
          const vpcs = Math.max(2, Number(document.getElementById('tgVpcs').value)||2);
          const gb = Math.max(0, Number(document.getElementById('tgGb').value)||0);
          const xaz = Math.min(100, Math.max(0, Number(document.getElementById('tgCrossAz').value)||0)) / 100;
          const tgwAttach = vpcs * 0.05 * 730;
          const tgwData = gb * 0.02;
          const tgwTotal = tgwAttach + tgwData;
          const peerData = gb * xaz * 0.02;
          const meshLinks = Math.round(vpcs * (vpcs - 1) / 2);
          const save = tgwTotal - peerData;
          document.getElementById('tgOut').innerHTML = `
            <div class="m-row"><span>Transit Gateway (${vpcs} attachments $${tgwAttach.toFixed(0)} + $${tgwData.toFixed(0)} data)</span><strong>$${tgwTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>VPC Peering ($0/hr · ${meshLinks} full-mesh links · cross-AZ data only)</span><strong>$${peerData.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Cost Delta (Peering saves $${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Topology Complexity</span><strong>${vpcs} TGW attachments vs ${meshLinks} Peering links</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcTGW);
        </script>
        """
    },
    {
        "slug": "aws-waf-vs-shield-advanced-cost-calculator",
        "short": "AWS WAF vs Shield Advanced",
        "title": "AWS WAF vs Shield Advanced Breakeven Cost Calculator (2026)",
        "desc": "Calculate monthly AWS WAF bills ($5/WebACL + $1/rule + $0.60/M requests) and find the exact traffic breakeven point vs AWS Shield Advanced ($3,000/mo flat including 50B WAF requests).",
        "badge": "AWS EDGE SECURITY FINOPS",
        "h1": "AWS WAF vs Shield Advanced Cost Calculator",
        "lead": "Estimate your monthly AWS WAF Web ACL, rule, and request inspection bill — and check whether high request volume makes Shield Advanced ($3,000/mo flat with 50B WAF requests included) cheaper.",
        "cta_text": "Want automated AWS Security & FinOps auditing for your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much does AWS WAF cost per million requests?", "Standard AWS WAF costs $5.00/month per Web ACL, $1.00/month per rule or managed rule group, and $0.60 per 1 million inspected requests (up to 1,500 WCUs)."),
            ("When does AWS Shield Advanced ($3,000/mo) become cheaper than standalone WAF?", "Shield Advanced waives standard AWS WAF Web ACL, rule, and request fees up to 50 billion requests/month. Purely on WAF request math, breakeven occurs around ~5 billion requests/month — though enterprises also buy it for 24/7 DRT support and DDoS cost protection."),
            ("Does Shield Advanced include Bot Control?", "No. Premium AWS WAF add-ons like Bot Control ($10/mo + per-request fees) and Fraud Control are billed separately even with Shield Advanced.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="wafAcls">Number of Web ACLs</label>
            <input id="wafAcls" type="number" class="input" value="3" min="1" oninput="calcWAF()">
            <label class="lbl" for="wafRules">Total Rules / Rule Groups (across all Web ACLs)</label>
            <input id="wafRules" type="number" class="input" value="18" min="1" oninput="calcWAF()">
            <label class="lbl" for="wafReqM">Monthly Inspected Requests (Millions)</label>
            <input id="wafReqM" type="number" class="input" value="500" min="1" oninput="calcWAF()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Edge Security Cost Breakdown</div>
            <div id="wafOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcWAF(){
          const acls = Math.max(1, Number(document.getElementById('wafAcls').value)||1);
          const rules = Math.max(0, Number(document.getElementById('wafRules').value)||0);
          const reqM = Math.max(0, Number(document.getElementById('wafReqM').value)||0);
          const wafTotal = acls * 5 + rules * 1 + reqM * 0.60;
          const shieldOverage = Math.max(0, reqM - 50000) * 0.15;
          const shieldTotal = 3000 + shieldOverage;
          const winner = shieldTotal < wafTotal ? 'AWS Shield Advanced (saves $' + (wafTotal - shieldTotal).toFixed(0) + '/mo)' : 'Standalone AWS WAF (saves $' + (shieldTotal - wafTotal).toFixed(0) + '/mo)';
          document.getElementById('wafOut').innerHTML = `
            <div class="m-row ${wafTotal <= shieldTotal ? 'good' : ''}"><span>Standalone AWS WAF (${acls} ACLs + ${rules} rules + ${reqM}M reqs)</span><strong>$${wafTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${shieldTotal < wafTotal ? 'good' : ''}"><span>AWS Shield Advanced ($3,000 flat · 50B WAF reqs included)</span><strong>$${shieldTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cost Winner</span><strong>${winner}</strong></div>
            <div class="m-row"><span>Pure WAF-Fee Breakeven Volume</span><strong>~5,000M (5B) reqs/mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcWAF);
        </script>
        """
    },
    {
        "slug": "aws-rds-extended-support-cost-calculator",
        "short": "RDS Extended Support",
        "title": "AWS RDS Extended Support Cost Calculator — MySQL 5.7/8.0 & PostgreSQL 11-13 (2026)",
        "desc": "Calculate your hidden AWS RDS & Aurora Extended Support surcharge ($0.10/vCPU-hr Years 1-2, $0.20/vCPU-hr Year 3 — doubled for Multi-AZ + Read Replicas) before automatic enrollment hits your bill.",
        "badge": "AWS DATABASE FINOPS · 2026",
        "h1": "AWS RDS Extended Support Cost Calculator",
        "lead": "RDS automatically enrolls end-of-standard-support MySQL & PostgreSQL databases into Extended Support ($0.10/vCPU-hr in Years 1–2, doubling to $0.20/vCPU-hr in Year 3 — and Multi-AZ doubles it again). Quantify your upgrade ROI.",
        "cta_text": "Want automated AWS FinOps detection for oversized & legacy RDS databases?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much does AWS RDS Extended Support cost per vCPU-hour?", "In US East regions, RDS Extended Support costs $0.10 per vCPU-hour during Years 1 and 2 past standard support, and jumps to $0.20 per vCPU-hour in Year 3+. Aurora Serverless v2 bills $0.085 (Years 1–2) and $0.170 (Year 3+) per ACU-hour."),
            ("Does Multi-AZ double RDS Extended Support charges?", "Yes. Both the primary instance and standby replica accrue vCPU-hour Extended Support fees, effectively doubling your monthly surcharge. Each Read Replica on the unsupported major version is also billed separately."),
            ("How do I stop paying AWS RDS Extended Support?", "Perform a major version upgrade (e.g., MySQL 5.7 → 8.0 → 8.4 or PostgreSQL 12/13 → 16/17) using Blue/Green Deployments for near-zero downtime, or decommission legacy staging databases.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="rdsVcpu">vCPUs per DB Instance (e.g. db.r6g.2xlarge = 8 vCPUs)</label>
            <input id="rdsVcpu" type="number" class="input" value="8" min="1" oninput="calcRDSExt()">
            <label class="lbl" for="rdsCount">Number of Primary DB Instances</label>
            <input id="rdsCount" type="number" class="input" value="2" min="1" oninput="calcRDSExt()">
            <label class="lbl" for="rdsMultiAz">Deployment Architecture</label>
            <select id="rdsMultiAz" class="input" onchange="calcRDSExt()">
              <option value="2" selected>Multi-AZ (2x vCPUs billed — Primary + Standby)</option>
              <option value="1">Single-AZ (1x vCPUs billed)</option>
            </select>
            <label class="lbl" for="rdsReplicas">Additional Read Replicas on Legacy Version</label>
            <input id="rdsReplicas" type="number" class="input" value="1" min="0" oninput="calcRDSExt()">
          </div>
          <div class="card">
            <div class="lbl">Avoidable RDS Extended Support Penalty (us-east-1 · 730 hrs)</div>
            <div id="rdsExtOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcRDSExt(){
          const vcpu = Math.max(1, Number(document.getElementById('rdsVcpu').value)||1);
          const count = Math.max(1, Number(document.getElementById('rdsCount').value)||1);
          const maz = Number(document.getElementById('rdsMultiAz').value)||1;
          const reps = Math.max(0, Number(document.getElementById('rdsReplicas').value)||0);
          const totalVcpus = (count * maz + reps) * vcpu;
          const yr12Mo = totalVcpus * 0.10 * 730;
          const yr3Mo = totalVcpus * 0.20 * 730;
          document.getElementById('rdsExtOut').innerHTML = `
            <div class="m-row"><span>Total Billable Legacy vCPUs (${count} primary × ${maz} + ${reps} replicas)</span><strong>${totalVcpus} vCPUs</strong></div>
            <div class="m-row"><span>Years 1–2 Penalty ($0.10/vCPU-hr)</span><strong>$${yr12Mo.toFixed(2)} /mo ($${(yr12Mo*12).toFixed(0)}/yr)</strong></div>
            <div class="m-row"><span>Year 3+ Penalty ($0.20/vCPU-hr — 2x spike)</span><strong>$${yr3Mo.toFixed(2)} /mo ($${(yr3Mo*12).toFixed(0)}/yr)</strong></div>
            <div class="m-row good"><span>Instant Savings by Upgrading Major Version</span><strong>$0.00 surcharge (100% avoided)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcRDSExt);
        </script>
        """
    },
    {
        "slug": "aws-kinesis-vs-msk-serverless-cost-calculator",
        "short": "Kinesis vs MSK Serverless",
        "title": "AWS Kinesis Data Streams vs Amazon MSK Serverless Cost Calculator (2026)",
        "desc": "Compare Amazon Kinesis Data Streams (Provisioned $0.015/shard-hr vs On-Demand $0.04/stream-hr + $0.08/GB) against Amazon MSK Serverless ($0.75/cluster-hr = ~$547.50/mo floor).",
        "badge": "AWS STREAMING FINOPS",
        "h1": "AWS Kinesis Data Streams vs MSK Serverless Calculator",
        "lead": "Amazon MSK Serverless carries a hidden ~$547.50/month cluster-hour floor before your first byte flows. Compare KDS Provisioned, KDS On-Demand, and MSK Serverless for your exact streaming throughput.",
        "cta_text": "Preparing for AWS Data Engineer (DEA-C01) or Solutions Architect (SAA-C03)?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/",
        "cta_btn": "Practice Free on CloudCert Lab →",
        "faqs": [
            ("Why is Amazon MSK Serverless so expensive at low traffic?", "MSK Serverless charges a flat $0.75 per cluster-hour (~$547.50/month) baseline fee plus $0.0015/partition-hour, $0.10/GB data-in, and $0.05/GB data-out — making it pricey for low-to-medium streams."),
            ("When is Kinesis Data Streams Provisioned cheaper than On-Demand?", "For steady, predictable streams. Each Provisioned shard costs ~$10.95/month ($0.015/hr) + $0.014/million PUT units and handles 1 MB/s ingest (~2.5 TB/month per shard), dramatically undercutting On-Demand's $0.08/GB ingest fee."),
            ("What is Kinesis On-Demand Advantage mode?", "KDS On-Demand Advantage reduces data ingest, retrieval, and extended retention unit rates by at least 60% compared to On-Demand Standard for higher-volume accounts.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ksGb">Monthly Data Ingested (GB)</label>
            <input id="ksGb" type="number" class="input" value="2000" min="1" oninput="calcStream()">
            <label class="lbl" for="ksConsumers">Number of Consumer Applications Reading Stream</label>
            <input id="ksConsumers" type="number" class="input" value="2" min="1" oninput="calcStream()">
            <label class="lbl" for="ksShards">Provisioned Shards / Kafka Partitions Needed</label>
            <input id="ksShards" type="number" class="input" value="4" min="1" oninput="calcStream()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Streaming Architecture Cost (us-east-1 · 730 hrs)</div>
            <div id="ksOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcStream(){
          const gb = Math.max(1, Number(document.getElementById('ksGb').value)||1);
          const cons = Math.max(1, Number(document.getElementById('ksConsumers').value)||1);
          const shards = Math.max(1, Number(document.getElementById('ksShards').value)||1);
          const putUnitsM = (gb * 1024 * 1024) / 25 / 1e6;
          const kdsProv = shards * 0.015 * 730 + putUnitsM * 0.014;
          const kdsOd = 0.04 * 730 + gb * 0.08 + gb * cons * 0.04;
          const msk = 0.75 * 730 + shards * 0.0015 * 730 + gb * 0.10 + gb * cons * 0.05;
          const minCost = Math.min(kdsProv, kdsOd, msk);
          const save = msk - minCost;
          document.getElementById('ksOut').innerHTML = `
            <div class="m-row ${kdsProv === minCost ? 'good' : ''}"><span>Kinesis Provisioned (${shards} shards + PUT units)</span><strong>$${kdsProv.toFixed(2)} /mo</strong></div>
            <div class="m-row ${kdsOd === minCost ? 'good' : ''}"><span>Kinesis On-Demand Standard ($29.20/mo + $0.08/GB in + $0.04/GB out)</span><strong>$${kdsOd.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Amazon MSK Serverless ($547.50/mo cluster floor + partitions + data)</span><strong>$${msk.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Savings vs MSK Serverless ($${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcStream);
        </script>
        """
    },
    {
        "slug": "aws-redshift-serverless-vs-athena-calculator",
        "short": "Redshift Serverless vs Athena",
        "title": "AWS Redshift Serverless (RPU) vs Amazon Athena ($5/TB) Cost Calculator (2026)",
        "desc": "Compare Amazon Redshift Serverless ($0.375/RPU-hr active compute + $0.024/GB RMS) vs Amazon Athena ($5.00/TB scanned, $0 idle) and see Parquet 90% scan reduction impact.",
        "badge": "AWS ANALYTICS FINOPS · 2026",
        "h1": "AWS Redshift Serverless vs Amazon Athena Calculator",
        "lead": "Decide between paying for active compute time (Redshift Serverless RPUs) vs paying per TB scanned on S3 (Amazon Athena) — including the massive impact of converting CSV/JSON to Apache Parquet.",
        "cta_text": "Studying for AWS Data Engineer Associate (DEA-C01) or SAA-C03?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-dea-c01/",
        "cta_btn": "Practice DEA-C01 Free on CloudCert Lab →",
        "faqs": [
            ("How much does Amazon Redshift Serverless cost per hour?", "In us-east-1, Redshift Serverless bills $0.375 per RPU-hour (minimum base capacity 4 RPUs = $1.50/active hour, billed per second with a 60-second minimum, $0 compute when idle) plus $0.024/GB-month for Redshift Managed Storage."),
            ("How much does Amazon Athena cost per TB scanned?", "Amazon Athena On-Demand bills $5.00 per Terabyte (TB) of data scanned (10 MB minimum per query) with $0 idle cost. Failed queries and DDL statements are free."),
            ("How can I cut Amazon Athena bills by up to 90%?", "Convert raw CSV/JSON files on S3 into columnar compressed formats like Apache Parquet or ORC and partition tables by date/region so Athena scans only required columns and partitions.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="anTb">Monthly Data Scanned by Queries (TB · Raw/Uncompressed)</label>
            <input id="anTb" type="number" class="input" value="50" min="0.1" step="0.5" oninput="calcAnalytics()">
            <label class="lbl" for="anFormat">S3 Data Format for Athena</label>
            <select id="anFormat" class="input" onchange="calcAnalytics()">
              <option value="1.0">Raw CSV / JSON (100% scanned)</option>
              <option value="0.20" selected>Apache Parquet + Partitioning (~80% less scanned)</option>
            </select>
            <label class="lbl" for="anRpu">Redshift Serverless Base RPUs (min 4)</label>
            <input id="anRpu" type="number" class="input" value="8" min="4" step="4" oninput="calcAnalytics()">
            <label class="lbl" for="anHrs">Redshift Active Query Hours per Month</label>
            <input id="anHrs" type="number" class="input" value="120" min="1" oninput="calcAnalytics()">
            <label class="lbl" for="anGb">Stored Warehouse Data (GB)</label>
            <input id="anGb" type="number" class="input" value="2000" min="1" oninput="calcAnalytics()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Serverless Analytics Cost (us-east-1)</div>
            <div id="anOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcAnalytics(){
          const tb = Math.max(0.1, Number(document.getElementById('anTb').value)||0.1);
          const factor = Number(document.getElementById('anFormat').value)||1.0;
          const rpu = Math.max(4, Number(document.getElementById('anRpu').value)||4);
          const hrs = Math.max(0, Number(document.getElementById('anHrs').value)||0);
          const gb = Math.max(0, Number(document.getElementById('anGb').value)||0);
          const athenaEffectiveTb = tb * factor;
          const athenaTotal = athenaEffectiveTb * 5.00 + gb * 0.023;
          const rsCompute = rpu * hrs * 0.375;
          const rsStorage = gb * 0.024;
          const rsTotal = rsCompute + rsStorage;
          const diff = Math.abs(athenaTotal - rsTotal);
          const winner = athenaTotal <= rsTotal ? 'Amazon Athena (saves $' + diff.toFixed(0) + '/mo)' : 'Redshift Serverless (saves $' + diff.toFixed(0) + '/mo)';
          document.getElementById('anOut').innerHTML = `
            <div class="m-row ${athenaTotal <= rsTotal ? 'good' : ''}"><span>Amazon Athena (${athenaEffectiveTb.toFixed(1)} TB scanned + S3 storage)</span><strong>$${athenaTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${rsTotal < athenaTotal ? 'good' : ''}"><span>Redshift Serverless (${rpu} RPUs × ${hrs}h = $${rsCompute.toFixed(0)} + $${rsStorage.toFixed(0)} RMS)</span><strong>$${rsTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cost Winner</span><strong>${winner}</strong></div>
            <div class="m-row"><span>Annualized Difference</span><strong>$${(diff*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAnalytics);
        </script>
        """
    },
    {
        "slug": "aws-ebs-snapshots-standard-vs-archive-calculator",
        "short": "EBS Snapshots vs Archive",
        "title": "AWS EBS Snapshots Standard vs Archive & AWS Backup Cold Storage Calculator (2026)",
        "desc": "Calculate 75% monthly backup savings moving long-term EBS snapshots from Standard ($0.05/GB-mo) to EBS Snapshots Archive / AWS Backup Cold Storage ($0.0125/GB-mo, 90-day min).",
        "badge": "AWS BACKUP FINOPS",
        "h1": "AWS EBS Snapshots Standard vs Archive Calculator",
        "lead": "Cut compliance and long-term EBS backup bills by up to 75% ($0.05 → $0.0125/GB-month) while accounting for the strict 90-day minimum retention and $0.03/GB restore fee.",
        "cta_text": "Want automated AWS storage & snapshot waste detection in CI/CD?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much cheaper is EBS Snapshots Archive than Standard?", "In us-east-1, EBS Snapshots Archive (and AWS Backup Cold Storage for EBS) costs $0.0125/GB-month vs $0.05/GB-month for Standard — an exact 75% storage discount."),
            ("What is the 90-day catch on EBS Snapshots Archive?", "Archived snapshots carry a strict 90-day minimum retention period. Deleting or permanently restoring before 90 days triggers a prorated early-deletion fee for the remaining days, plus a $0.03/GB retrieval fee."),
            ("Does AWS Backup Cold Storage for EBS use EBS Snapshots Archive?", "Yes. Under the hood, AWS Backup cold storage for EBS maps directly to the EBS Snapshots Archive tier with identical $0.0125/GB-month storage pricing and 90-day minimum retention.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="snGb">Total Retained Snapshot Data (GB)</label>
            <input id="snGb" type="number" class="input" value="10000" min="1" oninput="calcSnaps()">
            <label class="lbl" for="snMonths">Retention Duration (Months · Archive requires ≥3 mo)</label>
            <input id="snMonths" type="number" class="input" value="12" min="1" oninput="calcSnaps()">
            <label class="lbl" for="snRestorePct">Expected Data Restored Over Retention (%)</label>
            <input id="snRestorePct" type="number" class="input" value="5" min="0" max="100" oninput="calcSnaps()">
          </div>
          <div class="card">
            <div class="lbl">Total Cost Over Retention Window (us-east-1)</div>
            <div id="snOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSnaps(){
          const gb = Math.max(1, Number(document.getElementById('snGb').value)||1);
          const mo = Math.max(1, Number(document.getElementById('snMonths').value)||1);
          const restPct = Math.min(100, Math.max(0, Number(document.getElementById('snRestorePct').value)||0)) / 100;
          const stdTotal = gb * 0.05 * mo;
          const billedArchiveMo = Math.max(3, mo);
          const archStorage = gb * 0.0125 * billedArchiveMo;
          const archRestore = gb * restPct * 0.03;
          const archTotal = archStorage + archRestore;
          const save = stdTotal - archTotal;
          const pct = stdTotal ? Math.round((save / stdTotal) * 100) : 0;
          document.getElementById('snOut').innerHTML = `
            <div class="m-row"><span>EBS Snapshots Standard ($0.05/GB × ${mo} mo)</span><strong>$${stdTotal.toFixed(2)} total</strong></div>
            <div class="m-row good"><span>Archive / AWS Backup Cold (${billedArchiveMo} mo min + $${archRestore.toFixed(0)} restore)</span><strong>$${archTotal.toFixed(2)} total</strong></div>
            <div class="m-row ${save >= 0 ? 'good' : ''}"><span>Net Savings Over ${mo} Months (${pct}% off)</span><strong>$${save.toFixed(2)}</strong></div>
            <div class="m-row"><span>Average Monthly Storage Bill (Archive vs Standard)</span><strong>$${(archTotal/mo).toFixed(2)} vs $${(stdTotal/mo).toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSnaps);
        </script>
        """
    },
    {
        "slug": "aws-aurora-dsql-vs-serverless-vs-dynamodb-calculator",
        "short": "Aurora DSQL vs Serverless",
        "title": "Amazon Aurora DSQL vs Aurora Serverless v2 vs DynamoDB Cost Calculator (2026)",
        "desc": "Compare monthly Amazon Aurora DSQL ($8/M DPUs + $0.33/GB-mo + free tier) vs Aurora Serverless v2 ($0.12/ACU-hr) and DynamoDB On-Demand in us-east-1.",
        "badge": "AWS DATABASE FINOPS · 2026",
        "h1": "Amazon Aurora DSQL vs Aurora Serverless v2 vs DynamoDB Calculator",
        "lead": "Model request-based Distributed Processing Units (DPUs) on Amazon Aurora DSQL ($8.00/M DPUs, scale-to-zero) against Aurora Serverless v2 ACU-hours and DynamoDB On-Demand.",
        "cta_text": "Preparing for AWS SAA-C03, DEA-C01, or SAP-C03 database & architecture questions?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-saa-c03/",
        "cta_btn": "Practice Free AWS Architecture Qs →",
        "faqs": [
            ("How does Amazon Aurora DSQL pricing work in us-east-1?", "Aurora DSQL bills by Distributed Processing Units (DPUs) at $8.00 per million DPUs plus $0.33/GB-month storage, with a monthly free tier of 100,000 DPUs and 1 GB. Idle compute cost is $0.00."),
            ("When is Aurora DSQL cheaper than Aurora Serverless v2?", "For bursty, spiky, or multi-region active-active SQL workloads with low average utilization or long idle windows, Aurora DSQL avoids paying hourly ACU floors ($0.12/ACU-hr). Steady high-throughput OLTP often favors Aurora Serverless v2 or provisioned RDS."),
            ("How does DynamoDB On-Demand compare for key-value workloads?", "For non-relational key-value access patterns without SQL joins, DynamoDB On-Demand ($0.125/M reads, $0.625/M writes, $0.25/GB-month) usually undercuts distributed SQL engines.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="dsqlMillions">Monthly Database Operations / Requests (Millions)</label>
            <input id="dsqlMillions" type="number" class="input" value="15" min="0.1" step="0.5" oninput="calcDsql()">
            <label class="lbl" for="dsqlWritePct">Write Share (% of requests · reads vs writes/transactions)</label>
            <input id="dsqlWritePct" type="number" class="input" value="25" min="0" max="100" oninput="calcDsql()">
            <label class="lbl" for="dsqlGb">Database Storage Footprint (GB)</label>
            <input id="dsqlGb" type="number" class="input" value="50" min="1" oninput="calcDsql()">
            <label class="lbl" for="dsqlAcu">Aurora Serverless v2 Avg ACUs (0.5–128 when active)</label>
            <input id="dsqlAcu" type="number" class="input" value="2" min="0.5" step="0.5" oninput="calcDsql()">
            <label class="lbl" for="dsqlHours">Aurora Serverless v2 Active Hours / Month (730 = 24/7)</label>
            <input id="dsqlHours" type="number" class="input" value="730" min="1" max="730" oninput="calcDsql()">
          </div>
          <div class="card">
            <div class="lbl">Estimated Monthly Cost Comparison (us-east-1)</div>
            <div id="dsqlOut" class="metrics-box"></div>
            <div class="m-note">Estimates assume ~1.25 DPUs average per SQL query/write after 100k free DPUs &amp; 1 GB storage on Aurora DSQL; DynamoDB includes 25 GB free storage.</div>
          </div>
        </div>
        <script>
        function calcDsql(){
          const reqM = Math.max(0.1, Number(document.getElementById('dsqlMillions').value)||0.1);
          const wPct = Math.min(100, Math.max(0, Number(document.getElementById('dsqlWritePct').value)||0)) / 100;
          const gb = Math.max(1, Number(document.getElementById('dsqlGb').value)||1);
          const acus = Math.max(0.5, Number(document.getElementById('dsqlAcu').value)||0.5);
          const hrs = Math.min(730, Math.max(1, Number(document.getElementById('dsqlHours').value)||1));

          const dpusM = Math.max(0, reqM * (1 + wPct) - 0.1);
          const dsqlCompute = dpusM * 8.0;
          const dsqlStorage = Math.max(0, gb - 1) * 0.33;
          const dsqlTotal = dsqlCompute + dsqlStorage;

          const aurCompute = acus * hrs * 0.12;
          const aurStorage = gb * 0.10 + reqM * 0.20;
          const aurTotal = aurCompute + aurStorage;

          const readsM = reqM * (1 - wPct);
          const writesM = reqM * wPct;
          const ddbTotal = readsM * 0.125 + writesM * 0.625 + Math.max(0, gb - 25) * 0.25;

          const minCost = Math.min(dsqlTotal, aurTotal, ddbTotal);
          const winner = minCost === ddbTotal ? 'DynamoDB On-Demand (NoSQL)' : (minCost === dsqlTotal ? 'Amazon Aurora DSQL (Serverless SQL)' : 'Aurora Serverless v2');
          document.getElementById('dsqlOut').innerHTML = `
            <div class="m-row ${dsqlTotal === minCost ? 'good' : ''}"><span>Amazon Aurora DSQL (${dpusM.toFixed(1)}M billable DPUs + ${gb} GB)</span><strong>$${dsqlTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${aurTotal === minCost ? 'good' : ''}"><span>Aurora Serverless v2 (${acus} ACU × ${hrs}h + I/O)</span><strong>$${aurTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${ddbTotal === minCost ? 'good' : ''}"><span>DynamoDB On-Demand (${readsM.toFixed(1)}M R / ${writesM.toFixed(1)}M W)</span><strong>$${ddbTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest-Cost Engine</span><strong>${winner}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcDsql);
        </script>
        """
    },
    {
        "slug": "aws-app-runner-vs-ecs-fargate-calculator",
        "short": "App Runner vs ECS Fargate",
        "title": "AWS App Runner vs ECS Fargate Cost Calculator — Active vs Warm Idle (2026)",
        "desc": "Compare AWS App Runner ($0.064/active vCPU-hr + $0.007/GB-hr warm idle memory, $0 idle vCPU) against Amazon ECS Fargate ($0.04048/vCPU-hr always-on or Graviton ARM64 20% off).",
        "badge": "AWS CONTAINERS FINOPS · 2026",
        "h1": "AWS App Runner vs ECS Fargate Cost Calculator",
        "lead": "App Runner drops vCPU charges to $0 when idle (billing only $0.007/GB-hr for warm RAM), but its active vCPU rate ($0.064/hr) is 58% higher than Fargate. Find your exact active-traffic breakeven.",
        "cta_text": "Want a production Terraform ECS Fargate ARM64 Graviton + Bedrock AI starter?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Clone AWS AI SaaS Starter (MIT Free) →",
        "faqs": [
            ("How does AWS App Runner billing work when my app is idle?", "When no requests are being processed, App Runner stops billing vCPU ($0.00/hr) and bills only provisioned memory ($0.007/GB-hour in us-east-1) to keep the container warm with zero cold starts."),
            ("When is Amazon ECS Fargate cheaper than App Runner?", "When your service handles steady traffic (>45%–55% active time) or leverages ARM64 Graviton (~20% off), Compute Savings Plans (~20%–30% off), or Fargate Spot (~70% off), which App Runner does not support."),
            ("Does App Runner include a Load Balancer and TLS?", "Yes. App Runner includes built-in HTTPS load balancing, auto-scaling, and GitHub/ECR deployments — saving ~$16–$22/month vs provisioning a dedicated ALB in front of ECS Fargate for small apps.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="arVcpu">vCPUs per Container Instance</label>
            <input id="arVcpu" type="number" class="input" value="1" min="0.25" step="0.25" oninput="calcAR()">
            <label class="lbl" for="arGb">Memory per Container Instance (GB)</label>
            <input id="arGb" type="number" class="input" value="2" min="0.5" step="0.5" oninput="calcAR()">
            <label class="lbl" for="arActivePct">Percentage of Month Actively Serving Requests (%)</label>
            <input id="arActivePct" type="number" class="input" value="35" min="0" max="100" oninput="calcAR()">
            <label class="lbl" for="arCount">Number of Instances / Tasks</label>
            <input id="arCount" type="number" class="input" value="2" min="1" oninput="calcAR()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Container Compute Cost (us-east-1 · 730 hrs)</div>
            <div id="arOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcAR(){
          const vcpu = Math.max(0.25, Number(document.getElementById('arVcpu').value)||1);
          const gb = Math.max(0.5, Number(document.getElementById('arGb').value)||2);
          const actPct = Math.min(100, Math.max(0, Number(document.getElementById('arActivePct').value)||0)) / 100;
          const cnt = Math.max(1, Number(document.getElementById('arCount').value)||1);
          const arTotal = cnt * (vcpu * 730 * actPct * 0.064 + gb * 730 * 0.007);
          const fgX86 = cnt * 730 * (vcpu * 0.04048 + gb * 0.004445);
          const fgArm = cnt * 730 * (vcpu * 0.03238 + gb * 0.00356);
          const minCost = Math.min(arTotal, fgX86, fgArm);
          const winner = arTotal === minCost ? 'AWS App Runner' : 'ECS Fargate ARM64 Graviton';
          document.getElementById('arOut').innerHTML = `
            <div class="m-row ${arTotal === minCost ? 'good' : ''}"><span>AWS App Runner (${Math.round(actPct*100)}% active vCPU + 100% warm RAM)</span><strong>$${arTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>ECS Fargate Linux x86_64 (100% provisioned compute)</span><strong>$${fgX86.toFixed(2)} /mo</strong></div>
            <div class="m-row ${fgArm === minCost ? 'good' : ''}"><span>ECS Fargate ARM64 Graviton (~20% cheaper compute)</span><strong>$${fgArm.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Compute Winner (before ALB)</span><strong>${winner}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAR);
        </script>
        """
    },
    {
        "slug": "aws-cognito-pricing-calculator",
        "short": "Cognito Lite/Essentials/Plus",
        "title": "Amazon Cognito Pricing Calculator — Lite vs Essentials vs Plus Tiers (2026)",
        "desc": "Calculate monthly Amazon Cognito User Pool costs across Lite (10k free MAUs + $0.0055/MAU), Essentials (10k free + $0.015/MAU), Plus ($0.020/MAU, 0 free), and SAML/OIDC federation.",
        "badge": "AWS AUTH & SAAS FINOPS · 2026",
        "h1": "Amazon Cognito Pricing Calculator (Lite · Essentials · Plus)",
        "lead": "Estimate your SaaS authentication bill under AWS Cognito's 3 feature tiers — including the permanent 10,000 MAU free tier on Lite & Essentials vs $0 free allowance on Plus.",
        "cta_text": "Building a production AWS SaaS with Bedrock AI & Terraform?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Clone AWS AI SaaS Starter (MIT Free) →",
        "faqs": [
            ("How many free MAUs does Amazon Cognito include in 2026?", "Cognito includes a permanent free tier of 10,000 Monthly Active Users (MAUs) per AWS account/organization on the Lite and Essentials tiers for direct/social sign-ins. The Plus tier has 0 free MAUs."),
            ("What is the price difference between Cognito Lite, Essentials, and Plus?", "Above 10,000 MAUs, Lite starts at $0.0055/MAU, Essentials is a flat $0.015/MAU (adds passkeys, passwordless, email OTP), and Plus is $0.020/MAU from user #1 (adds adaptive threat protection)."),
            ("How are SAML / OIDC enterprise federated users billed in Cognito?", "Enterprise SAML/OIDC federated MAUs have only 50 free MAUs per account, after which they are billed at $0.015/MAU regardless of your user pool tier.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="cgMau">Direct / Social Monthly Active Users (MAUs)</label>
            <input id="cgMau" type="number" class="input" value="25000" min="0" oninput="calcCognito()">
            <label class="lbl" for="cgFed">Enterprise SAML / OIDC Federated MAUs</label>
            <input id="cgFed" type="number" class="input" value="500" min="0" oninput="calcCognito()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon Cognito Cost by Tier</div>
            <div id="cgOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcCognito(){
          const mau = Math.max(0, Number(document.getElementById('cgMau').value)||0);
          const fed = Math.max(0, Number(document.getElementById('cgFed').value)||0);
          const fedCost = Math.max(0, fed - 50) * 0.015;
          const billMau = Math.max(0, mau - 10000);
          const lite = billMau * 0.0055 + fedCost;
          const ess = billMau * 0.015 + fedCost;
          const plus = mau * 0.020 + fedCost;
          const save = plus - lite;
          document.getElementById('cgOut').innerHTML = `
            <div class="m-row good"><span>Cognito Lite (10k free + $0.0055/MAU + SAML $${fedCost.toFixed(2)})</span><strong>$${lite.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Cognito Essentials (Default · 10k free + $0.015/MAU · Passkeys)</span><strong>$${ess.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Cognito Plus (0 free · $0.020/MAU · Threat Protection)</span><strong>$${plus.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Savings Choosing Lite vs Plus ($${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcCognito);
        </script>
        """
    },
    {
        "slug": "aws-glue-vs-emr-serverless-calculator",
        "short": "AWS Glue vs EMR Serverless",
        "title": "AWS Glue (DPU) vs Amazon EMR Serverless (vCPU/RAM) Cost Calculator (2026)",
        "desc": "Compare AWS Glue Standard ($0.44/DPU-hr), Glue Flex ($0.29/DPU-hr), and Glue Graviton ($0.277/DPU-hr) against Amazon EMR Serverless ($0.052624/vCPU-hr + $0.0057785/GB-hr).",
        "badge": "AWS DATA & ETL FINOPS · 2026",
        "h1": "AWS Glue vs Amazon EMR Serverless Cost Calculator",
        "lead": "1 AWS Glue DPU equals 4 vCPUs and 16 GB RAM ($0.44/hr Standard), whereas the exact same 4 vCPU + 16 GB block on EMR Serverless costs ~$0.303/hr. Compare Spark ETL costs for your workload.",
        "cta_text": "Preparing for AWS Data Engineer Associate (DEA-C01)?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/exams/aws-dea-c01/",
        "cta_btn": "Practice DEA-C01 Free on CloudCert Lab →",
        "faqs": [
            ("How much cheaper is Amazon EMR Serverless than AWS Glue Standard?", "In us-east-1, 1 standard AWS Glue DPU (4 vCPU + 16 GB RAM) costs $0.44/hour, while the exact equivalent compute block on EMR Serverless costs ~$0.303/hour (~31% cheaper raw compute)."),
            ("What is AWS Glue Flex Execution?", "AWS Glue Flex runs non-urgent batch ETL jobs on spare capacity at ~$0.29/DPU-hour (34% off Standard), while Glue Graviton workers run at ~$0.277/DPU-hour."),
            ("When should I choose EMR Serverless over AWS Glue?", "Choose EMR Serverless for heavy Apache Spark/Hive pipelines where custom vCPU-to-RAM ratios save significant money, or when migrating open-source Spark code without Glue-specific abstractions.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="glDpus">Workers / Equivalent DPUs (1 DPU = 4 vCPU + 16 GB RAM)</label>
            <input id="glDpus" type="number" class="input" value="10" min="1" oninput="calcETL()">
            <label class="lbl" for="glHrs">Monthly Active Spark Job Hours</label>
            <input id="glHrs" type="number" class="input" value="150" min="1" oninput="calcETL()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Serverless Spark ETL Cost (us-east-1)</div>
            <div id="etlOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcETL(){
          const dpus = Math.max(1, Number(document.getElementById('glDpus').value)||1);
          const hrs = Math.max(1, Number(document.getElementById('glHrs').value)||1);
          const dpuHrs = dpus * hrs;
          const glueStd = dpuHrs * 0.44;
          const glueFlex = dpuHrs * 0.29;
          const glueGrav = dpuHrs * 0.277;
          const emrBlockHr = 4 * 0.052624 + 16 * 0.0057785;
          const emrTotal = dpuHrs * emrBlockHr;
          const saveEmr = glueStd - emrTotal;
          document.getElementById('etlOut').innerHTML = `
            <div class="m-row"><span>AWS Glue Standard ($0.44/DPU-hr · ${dpuHrs} DPU-hrs)</span><strong>$${glueStd.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Amazon EMR Serverless (~$0.303/hr eq · custom vCPU/RAM)</span><strong>$${emrTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>AWS Glue Flex ($0.29/DPU-hr) / Graviton ($0.277/DPU-hr)</span><strong>$${glueFlex.toFixed(2)} / $${glueGrav.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>EMR Serverless Savings vs Glue Standard ($${(saveEmr*12).toFixed(0)}/yr)</span><strong>$${saveEmr.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcETL);
        </script>
        """
    },
    {
        "slug": "aws-cloudtrail-and-guardduty-cost-calculator",
        "short": "CloudTrail & GuardDuty",
        "title": "AWS CloudTrail & Amazon GuardDuty Security Cost Calculator (2026)",
        "desc": "Estimate monthly AWS CloudTrail (free 1st management copy, $2/100k extra, $0.10/100k data events) and Amazon GuardDuty ($4/M CloudTrail events + tiered VPC Flow/DNS logs per GB).",
        "badge": "AWS SECURITY FINOPS · 2026",
        "h1": "AWS CloudTrail & GuardDuty Cost Calculator",
        "lead": "Catch duplicate CloudTrail management trails ($2.00/100k events) and estimate Amazon GuardDuty threat detection costs across CloudTrail, VPC Flow Logs, and DNS logs.",
        "cta_text": "Want automated AWS security & FinOps auditing in CI/CD & VS Code?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Why is my AWS CloudTrail bill unexpectedly high?", "Your first trail delivering Management Events to S3 is free, but every additional duplicate trail in the same region costs $2.00 per 100,000 management events. Enabling S3/Lambda Data Events ($0.10/100k) on noisy buckets also drives sudden spikes."),
            ("How is Amazon GuardDuty priced for VPC Flow Logs and DNS logs?", "GuardDuty bills $4.00 per million CloudTrail management events plus tiered rates for VPC Flow & DNS logs: $1.00/GB (first 500 GB), $0.50/GB (next 2,000 GB), and $0.25/GB over 2,500 GB."),
            ("Does CloudTrail Lake replace S3 trails?", "CloudTrail Lake bills per GB ingested (~$2.50/GB starting tier) + SQL query scan fees, while S3 trails + Athena are often cheaper for high-volume long-term compliance archives.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ctMgmtM">Monthly CloudTrail Management Events (Millions)</label>
            <input id="ctMgmtM" type="number" class="input" value="10" min="0" oninput="calcSec()">
            <label class="lbl" for="ctDup">Extra Duplicate Management Trails (0 = optimal)</label>
            <input id="ctDup" type="number" class="input" value="1" min="0" oninput="calcSec()">
            <label class="lbl" for="ctDataM">Monthly S3 / Lambda Data Events Logged (Millions)</label>
            <input id="ctDataM" type="number" class="input" value="50" min="0" oninput="calcSec()">
            <label class="lbl" for="gdGb">Monthly VPC Flow + DNS Logs Analyzed by GuardDuty (GB)</label>
            <input id="gdGb" type="number" class="input" value="800" min="0" oninput="calcSec()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Security Logging &amp; Threat Detection Cost</div>
            <div id="secOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSec(){
          const mgmtM = Math.max(0, Number(document.getElementById('ctMgmtM').value)||0);
          const dup = Math.max(0, Number(document.getElementById('ctDup').value)||0);
          const dataM = Math.max(0, Number(document.getElementById('ctDataM').value)||0);
          const gdGb = Math.max(0, Number(document.getElementById('gdGb').value)||0);
          const ctDupWaste = dup * mgmtM * 10 * 2.00;
          const ctDataCost = dataM * 10 * 0.10;
          const gdCt = mgmtM * 4.00;
          const t1 = Math.min(gdGb, 500) * 1.00;
          const t2 = Math.min(Math.max(0, gdGb - 500), 2000) * 0.50;
          const t3 = Math.max(0, gdGb - 2500) * 0.25;
          const gdTotal = gdCt + t1 + t2 + t3;
          const total = ctDupWaste + ctDataCost + gdTotal;
          document.getElementById('secOut').innerHTML = `
            <div class="m-row ${ctDupWaste > 0 ? '' : 'good'}"><span>Duplicate CloudTrail Mgmt Trails Waste (${dup} extra)</span><strong>$${ctDupWaste.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>CloudTrail Data Events (${dataM}M events @ $0.10/100k)</span><strong>$${ctDataCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Amazon GuardDuty ($${gdCt.toFixed(0)} CT + $${(t1+t2+t3).toFixed(0)} Flow/DNS)</span><strong>$${gdTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Total Monthly Spend (Remove duplicate trails to save $${(ctDupWaste*12).toFixed(0)}/yr)</span><strong>$${total.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSec);
        </script>
        """
    },
    {
        "slug": "aws-s3-express-one-zone-vs-standard-calculator",
        "short": "S3 Express One Zone vs Standard",
        "title": "Amazon S3 Express One Zone vs S3 Standard Cost Calculator (2026)",
        "desc": "Compare Amazon S3 Standard ($0.023/GB + $0.005/1k PUT, $0.0004/1k GET) vs S3 Express One Zone ($0.11/GB + 80% cheaper PUT/GET requests) for high-frequency ML & analytics.",
        "badge": "AWS HIGH-PERF STORAGE FINOPS",
        "h1": "Amazon S3 Express One Zone vs S3 Standard Calculator",
        "lead": "S3 Express One Zone costs ~4.8x more per GB stored ($0.11 vs $0.023) but slashes PUT/GET request fees by up to 80% with single-digit millisecond latency. Find your request-volume breakeven.",
        "cta_text": "Want automated AWS storage & FinOps optimization in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("When is Amazon S3 Express One Zone actually cheaper than S3 Standard?", "For request-heavy workloads (hundreds of millions of small PUT/GET calls per month on a relatively small hot dataset), where S3 Express One Zone's 80% lower request rates outweigh its higher $0.11/GB storage price."),
            ("What are the exact request prices for S3 Express One Zone vs S3 Standard?", "In us-east-1, PUT requests drop from $0.005 to $0.00113 per 1,000, and GET requests drop from $0.0004 to $0.00003 per 1,000 — making it ideal for AI/ML training checkpoints and low-latency analytics."),
            ("Does S3 Express One Zone replicate across multiple Availability Zones?", "No. Directory buckets store data in a single Availability Zone for single-digit millisecond latency; keep durable master copies in S3 Standard if multi-AZ resilience is required.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="s3xGb">Hot Dataset Size Stored (GB)</label>
            <input id="s3xGb" type="number" class="input" value="500" min="1" oninput="calcS3X()">
            <label class="lbl" for="s3xPutM">Monthly PUT / Write Requests (Millions)</label>
            <input id="s3xPutM" type="number" class="input" value="50" min="0" oninput="calcS3X()">
            <label class="lbl" for="s3xGetM">Monthly GET / Read Requests (Millions)</label>
            <input id="s3xGetM" type="number" class="input" value="500" min="0" oninput="calcS3X()">
          </div>
          <div class="card">
            <div class="lbl">Monthly S3 Storage + Request Cost (us-east-1)</div>
            <div id="s3xOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcS3X(){
          const gb = Math.max(1, Number(document.getElementById('s3xGb').value)||1);
          const putM = Math.max(0, Number(document.getElementById('s3xPutM').value)||0);
          const getM = Math.max(0, Number(document.getElementById('s3xGetM').value)||0);
          const std = gb * 0.023 + putM * 1000 * 0.005 + getM * 1000 * 0.0004;
          const exp = gb * 0.11 + putM * 1000 * 0.00113 + getM * 1000 * 0.00003;
          const diff = Math.abs(std - exp);
          const winner = exp < std ? 'S3 Express One Zone (saves $' + diff.toFixed(0) + '/mo)' : 'S3 Standard (saves $' + diff.toFixed(0) + '/mo)';
          document.getElementById('s3xOut').innerHTML = `
            <div class="m-row ${std <= exp ? 'good' : ''}"><span>Amazon S3 Standard (3+ AZs · $0.023/GB + requests)</span><strong>$${std.toFixed(2)} /mo</strong></div>
            <div class="m-row ${exp < std ? 'good' : ''}"><span>S3 Express One Zone (1 AZ · $0.11/GB · -80% request fees)</span><strong>$${exp.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Cost Winner</span><strong>${winner}</strong></div>
            <div class="m-row"><span>Annualized Difference</span><strong>$${(diff*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcS3X);
        </script>
        """
    },
    {
        "slug": "aws-route53-pricing-calculator",
        "short": "Route 53 DNS & Health Checks",
        "title": "Amazon Route 53 Pricing Calculator — Hosted Zones, Queries & Health Checks (2026)",
        "desc": "Calculate monthly Amazon Route 53 DNS costs: Hosted Zones ($0.50 first 25, $0.10 after), Standard ($0.40/M) vs Latency ($0.60/M) vs Free AWS Alias queries, and Health Checks.",
        "badge": "AWS NETWORKING & DNS FINOPS",
        "h1": "Amazon Route 53 Pricing Calculator",
        "lead": "Estimate Route 53 hosted zone fees, DNS query charges (remember: Alias queries to CloudFront, ALB & S3 are $0.00!), and optional HTTPS/fast health check add-ons.",
        "cta_text": "Studying AWS Networking & DNS for SAA-C03 or DVA-C03?",
        "cta_link": "https://gabhack.github.io/cloudcert-lab/",
        "cta_btn": "Practice Free on CloudCert Lab →",
        "faqs": [
            ("Are Amazon Route 53 Alias queries really free?", "Yes. Route 53 charges $0.00 for Alias queries mapped directly to AWS resources including CloudFront distributions, Elastic Load Balancers (ALB/NLB), S3 website endpoints, and API Gateway."),
            ("How much do Route 53 Hosted Zones cost per month?", "The first 25 hosted zones cost $0.50/month each, and hosted zones 26+ drop to $0.10/month each. Private hosted zone queries are free."),
            ("Why do Route 53 Health Checks sometimes cost more than expected?", "Basic AWS endpoint checks are $0.50/mo ($0.75 external), but optional features like HTTPS (+$1), 10-second fast interval (+$1), string matching (+$2), and latency measurement (+$1) stack per health check.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="r53Zones">Number of Public Hosted Zones</label>
            <input id="r53Zones" type="number" class="input" value="10" min="1" oninput="calcR53()">
            <label class="lbl" for="r53StdM">Monthly Non-Alias Standard DNS Queries (Millions)</label>
            <input id="r53StdM" type="number" class="input" value="25" min="0" oninput="calcR53()">
            <label class="lbl" for="r53LatM">Monthly Latency / Geo-Routing Queries (Millions)</label>
            <input id="r53LatM" type="number" class="input" value="10" min="0" oninput="calcR53()">
            <label class="lbl" for="r53Hc">AWS Endpoint Health Checks ($0.50/mo each)</label>
            <input id="r53Hc" type="number" class="input" value="4" min="0" oninput="calcR53()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon Route 53 Bill Breakdown</div>
            <div id="r53Out" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcR53(){
          const z = Math.max(1, Number(document.getElementById('r53Zones').value)||1);
          const stdM = Math.max(0, Number(document.getElementById('r53StdM').value)||0);
          const latM = Math.max(0, Number(document.getElementById('r53LatM').value)||0);
          const hc = Math.max(0, Number(document.getElementById('r53Hc').value)||0);
          const zoneCost = Math.min(z, 25) * 0.50 + Math.max(0, z - 25) * 0.10;
          const qCost = stdM * 0.40 + latM * 0.60;
          const hcCost = hc * 0.50;
          const total = zoneCost + qCost + hcCost;
          document.getElementById('r53Out').innerHTML = `
            <div class="m-row"><span>Hosted Zones (${z} zones · $0.50 first 25 / $0.10 26+)</span><strong>$${zoneCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>DNS Queries (${stdM}M Std + ${latM}M Latency · Alias = $0)</span><strong>$${qCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Health Checks (${hc} basic AWS checks)</span><strong>$${hcCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Total Estimated Route 53 Monthly Bill</span><strong>$${total.toFixed(2)} /mo ($${(total*12).toFixed(0)}/yr)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcR53);
        </script>
        """
    },
    {
        "slug": "aws-ses-vs-sendgrid-vs-resend-calculator",
        "short": "Amazon SES vs SendGrid vs Resend",
        "title": "Amazon SES vs SendGrid vs Resend Transactional Email Cost Calculator (2026)",
        "desc": "Compare transactional email costs per 1,000 emails across Amazon SES ($0.10/1k À la carte, $0.16/1k Essentials), Resend ($20/50k + $0.90/1k), and SendGrid ($19.95–$89.95+).",
        "badge": "AWS SAAS EMAIL FINOPS · 2026",
        "h1": "Amazon SES vs SendGrid vs Resend Cost Calculator",
        "lead": "Transactional email SaaS markups add up fast at scale. Compare Amazon SES ($0.10/1k emails À la carte) against Resend and SendGrid — with or without Dedicated IPs.",
        "cta_text": "Building a production AWS SaaS with Bedrock AI & Terraform?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Clone AWS AI SaaS Starter (MIT Free) →",
        "faqs": [
            ("How much does Amazon SES cost per 1,000 emails in 2026?", "Amazon SES costs $0.10 per 1,000 emails on À la carte pricing (or $0.16/1k on the newer Essentials plan) with $0 monthly base fee. Standard dedicated IPs add $24.95/month each."),
            ("How much cheaper is Amazon SES than Resend or SendGrid?", "At 500,000 emails/month without dedicated IPs, Amazon SES À la carte costs ~$50/month vs ~$200–$425/month on Resend or SendGrid — saving 75%–85% on raw email delivery."),
            ("When should I choose Resend or SendGrid over Amazon SES?", "Choose Resend or SendGrid when your team prioritizes React Email templates, built-in open/click analytics UI, and managed IP warm-up over raw per-email savings.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="emK">Monthly Transactional Emails Sent (Thousands)</label>
            <input id="emK" type="number" class="input" value="250" min="1" oninput="calcEmail()">
            <label class="lbl" for="emIp">Dedicated IP Required?</label>
            <select id="emIp" class="input" onchange="calcEmail()">
              <option value="no" selected>No — Shared IP Pool</option>
              <option value="yes">Yes — 1 Dedicated IP</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Transactional Email Cost Comparison</div>
            <div id="emOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEmail(){
          const k = Math.max(1, Number(document.getElementById('emK').value)||1);
          const ip = document.getElementById('emIp').value === 'yes';
          const ses = k * 0.10 + (ip ? 24.95 : 0);
          const resendBase = k <= 50 ? 20 : (20 + (k - 50) * 0.90);
          const resend = resendBase + (ip ? 30 : 0);
          const sg = ip ? (89.95 + Math.max(0, k - 100) * 0.85) : (k <= 50 ? 19.95 : (19.95 + (k - 50) * 1.10));
          const save = Math.min(resend, sg) - ses;
          document.getElementById('emOut').innerHTML = `
            <div class="m-row good"><span>Amazon SES À la carte ($0.10/1k${ip ? ' + $24.95 IP' : ''})</span><strong>$${ses.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Resend ($20/50k + $0.90/1k overage${ip ? ' + $30 IP' : ''})</span><strong>$${resend.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>SendGrid (${ip ? 'Pro $89.95 incl. IP' : 'Essentials $19.95/50k'})</span><strong>$${sg.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings with Amazon SES ($${(Math.max(0,save)*12).toFixed(0)}/yr)</span><strong>$${Math.max(0, save).toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEmail);
        </script>
        """
    },
    {
        "slug": "aws-efs-standard-vs-ia-elastic-calculator",
        "short": "EFS Standard vs IA & Elastic",
        "title": "Amazon EFS Standard vs Infrequent Access & Elastic Throughput Calculator (2026)",
        "desc": "Calculate up to 92% Amazon EFS storage savings using Lifecycle Management to move cold files from Standard ($0.30/GB) to Infrequent Access ($0.016/GB + $0.01/GB read) with Elastic Throughput.",
        "badge": "AWS SHARED STORAGE FINOPS",
        "h1": "Amazon EFS Standard vs IA & Elastic Throughput Calculator",
        "lead": "EFS Standard costs $0.30/GB-month (13x more than S3), but enabling EFS Lifecycle Management shifts cold files to Infrequent Access at $0.016/GB-month (~95% off).",
        "cta_text": "Want automated AWS storage & FinOps detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much cheaper is Amazon EFS Infrequent Access (IA) than Standard?", "In us-east-1, EFS Standard Regional costs $0.30/GB-month while EFS IA Regional costs $0.016/GB-month (~95% cheaper) plus a $0.01/GB fee when reading cold files."),
            ("How is Amazon EFS Elastic Throughput billed?", "Elastic Throughput scales automatically with zero capacity planning and charges $0.03 per GB read and $0.07 per GB written, compared to Provisioned Throughput at ~$6.60 per MB/s-month."),
            ("When should I use S3 instead of EFS?", "Use EFS only when multiple EC2, ECS Fargate, or Lambda containers require a shared POSIX NFS filesystem. For static assets, backups, or unstructured objects, Amazon S3 ($0.023/GB) is 13x cheaper than EFS Standard.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="efsGb">Total EFS Filesystem Size (GB)</label>
            <input id="efsGb" type="number" class="input" value="2000" min="1" oninput="calcEFS()">
            <label class="lbl" for="efsIaPct">Cold Files Eligible for EFS Lifecycle IA (%)</label>
            <input id="efsIaPct" type="number" class="input" value="80" min="0" max="100" oninput="calcEFS()">
            <label class="lbl" for="efsReadGb">Monthly Data Read via Elastic Throughput (GB)</label>
            <input id="efsReadGb" type="number" class="input" value="500" min="0" oninput="calcEFS()">
            <label class="lbl" for="efsWriteGb">Monthly Data Written via Elastic Throughput (GB)</label>
            <input id="efsWriteGb" type="number" class="input" value="200" min="0" oninput="calcEFS()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon EFS Cost Breakdown (us-east-1)</div>
            <div id="efsOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEFS(){
          const gb = Math.max(1, Number(document.getElementById('efsGb').value)||1);
          const iaPct = Math.min(100, Math.max(0, Number(document.getElementById('efsIaPct').value)||0)) / 100;
          const rGb = Math.max(0, Number(document.getElementById('efsReadGb').value)||0);
          const wGb = Math.max(0, Number(document.getElementById('efsWriteGb').value)||0);
          const elastic = rGb * 0.03 + wGb * 0.07;
          const allStd = gb * 0.30 + elastic;
          const withIa = gb * (1 - iaPct) * 0.30 + gb * iaPct * 0.016 + (rGb * iaPct * 0.01) + elastic;
          const save = allStd - withIa;
          const pct = allStd ? Math.round((save / allStd) * 100) : 0;
          document.getElementById('efsOut').innerHTML = `
            <div class="m-row"><span>100% EFS Standard ($0.30/GB + $${elastic.toFixed(0)} Elastic)</span><strong>$${allStd.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With Lifecycle IA (${Math.round(iaPct*100)}% @ $0.016/GB + IA reads)</span><strong>$${withIa.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings Enabling EFS Lifecycle (${pct}% off)</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Annualized EFS Storage Savings</span><strong>$${(save*12).toFixed(2)} /yr</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEFS);
        </script>
        """
    },
    {
        "slug": "mcp-server-ai-agent-roi-cost-calculator",
        "short": "MCP Server & AI Agent ROI",
        "title": "AI Agent & MCP Server Cost & ROI Calculator — Tool Schema Token Overhead & Prompt Caching (2026)",
        "desc": "Calculate monthly LLM token costs, MCP tool-definition schema overhead, 50-80% prompt caching savings, hosting spend, net monthly value, and payback period for production AI Agents.",
        "badge": "AI AGENT & MCP FINOPS",
        "h1": "AI Agent & MCP Server Cost & ROI Calculator",
        "lead": "Every MCP tool call injects tool JSON schemas into the LLM context window. Model your true AI Agent TCO, prompt caching savings (up to 80% off cached input tokens), hosting, and ROI payback days.",
        "cta_text": "Want the production blueprint for MCP Servers & AI Agents on AWS?",
        "cta_link": "https://www.amazon.com/dp/B0HTKF39YF",
        "cta_btn": "Get MCP & AI Agents Handbook ($2.99 / KU $0) →",
        "faqs": [
            ("Why do MCP servers increase LLM token costs?", "Every agent turn sends the JSON definitions of all connected MCP tools plus tool call outputs in the input context. Using Prompt Caching cuts repeated tool-schema input token costs by 50% to 90%."),
            ("How much does it cost to host a production MCP server?", "Serverless or container-hosted MCP servers on AWS Lambda, ECS Fargate, or Apify typically cost $5 to $150/month depending on concurrency, while the LLM API tokens drive the variable cost."),
            ("What is a typical payback period for a B2B AI Agent?", "Support triage, WhatsApp booking, and internal DevOps agents that deflect 80–250 human hours per month typically achieve full payback in 15 to 60 days.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="mcpRuns">Monthly Agent Runs (Conversations / Workflows)</label>
            <input id="mcpRuns" type="number" class="input" value="10000" min="100" oninput="calcMCP()">
            <label class="lbl" for="mcpTurns">Avg Tool-Call Turns per Run</label>
            <input id="mcpTurns" type="number" class="input" value="4" min="1" max="30" oninput="calcMCP()">
            <label class="lbl" for="mcpSchema">MCP Tool Schema + System Prompt Size (Input Tokens)</label>
            <input id="mcpSchema" type="number" class="input" value="3500" min="200" oninput="calcMCP()">
            <label class="lbl" for="mcpOutTok">Avg Output Tokens per Turn</label>
            <input id="mcpOutTok" type="number" class="input" value="450" min="50" oninput="calcMCP()">
            <label class="lbl" for="mcpModel">LLM Pricing Tier (Input / Output per 1M tokens)</label>
            <select id="mcpModel" class="input" onchange="calcMCP()">
              <option value="3.0,15.0">Claude Sonnet 4 / Bedrock ($3.00 in / $15.00 out)</option>
              <option value="0.8,4.0">Claude Haiku 4 / Bedrock ($0.80 in / $4.00 out)</option>
              <option value="0.8,3.2">Amazon Nova Pro ($0.80 in / $3.20 out)</option>
              <option value="0.3,2.5">Gemini 2.5 Flash ($0.30 in / $2.50 out)</option>
            </select>
            <label class="lbl" for="mcpCache">Prompt Caching Hit Rate on MCP Schemas (%)</label>
            <input id="mcpCache" type="number" class="input" value="75" min="0" max="95" oninput="calcMCP()">
            <label class="lbl" for="mcpHours">Human Hours Saved per Month × Hourly Rate ($/hr)</label>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.6rem;">
              <input id="mcpHours" type="number" class="input" value="120" min="1" oninput="calcMCP()" aria-label="Hours saved">
              <input id="mcpRate" type="number" class="input" value="35" min="5" oninput="calcMCP()" aria-label="Hourly rate USD">
            </div>
            <label class="lbl" for="mcpBuild">One-Time Build / Integration Cost ($) &amp; Monthly Hosting ($)</label>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.6rem;">
              <input id="mcpBuild" type="number" class="input" value="3500" min="0" oninput="calcMCP()" aria-label="Build cost USD">
              <input id="mcpHost" type="number" class="input" value="45" min="0" oninput="calcMCP()" aria-label="Monthly hosting USD">
            </div>
          </div>
          <div class="card">
            <div class="lbl">Monthly AI Agent &amp; MCP Server Economics</div>
            <div id="mcpOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcMCP(){
          const runs = Math.max(1, Number(document.getElementById('mcpRuns').value)||1);
          const turns = Math.max(1, Number(document.getElementById('mcpTurns').value)||1);
          const schema = Math.max(100, Number(document.getElementById('mcpSchema').value)||100);
          const outTok = Math.max(10, Number(document.getElementById('mcpOutTok').value)||10);
          const [inP, outP] = document.getElementById('mcpModel').value.split(',').map(Number);
          const cacheHit = Math.min(95, Math.max(0, Number(document.getElementById('mcpCache').value)||0)) / 100;
          const hours = Math.max(0, Number(document.getElementById('mcpHours').value)||0);
          const rate = Math.max(0, Number(document.getElementById('mcpRate').value)||0);
          const build = Math.max(0, Number(document.getElementById('mcpBuild').value)||0);
          const host = Math.max(0, Number(document.getElementById('mcpHost').value)||0);

          const totalTurns = runs * turns;
          const uncachedInM = (totalTurns * (schema + 600)) / 1e6;
          const outM = (totalTurns * outTok) / 1e6;
          const noCacheLlm = uncachedInM * inP + outM * outP;
          const cachedSchemaM = (totalTurns * schema * cacheHit) / 1e6;
          const freshInM = uncachedInM - cachedSchemaM;
          const withCacheLlm = (freshInM * inP) + (cachedSchemaM * inP * 0.10) + (outM * outP);
          const cacheSave = noCacheLlm - withCacheLlm;
          const totalRun = withCacheLlm + host;
          const grossValue = hours * rate;
          const netMonthly = grossValue - totalRun;
          const paybackDays = netMonthly > 0 ? Math.ceil((build / netMonthly) * 30) : 0;

          document.getElementById('mcpOut').innerHTML = `
            <div class="m-row"><span>LLM Tokens Without Prompt Caching</span><strong>$${noCacheLlm.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>LLM Tokens With ${Math.round(cacheHit*100)}% MCP Schema Caching</span><strong>$${withCacheLlm.toFixed(2)} /mo (saves $${cacheSave.toFixed(2)})</strong></div>
            <div class="m-row"><span>Total Monthly Run Cost (LLM + $${host} Hosting)</span><strong>$${totalRun.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Gross Human Labor Value Saved (${hours}h × $${rate})</span><strong>$${grossValue.toFixed(2)} /mo</strong></div>
            <div class="m-row ${netMonthly > 0 ? 'good' : ''}"><span>Net Monthly ROI Value</span><strong>$${netMonthly.toFixed(2)} /mo</strong></div>
            <div class="m-row ${paybackDays > 0 && paybackDays <= 90 ? 'good' : ''}"><span>Estimated Payback Period (Build $${build.toLocaleString()})</span><strong>${netMonthly > 0 ? paybackDays + ' days' : 'Adjust volume/model'}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcMCP);
        </script>
        """
    },
    {
        "slug": "aws-serverless-vs-ec2-tco-calculator",
        "short": "Serverless vs EC2 TCO",
        "title": "AWS Serverless (Lambda + Fargate) vs EC2 TCO Cost Calculator (Free 2026 Migration Estimator)",
        "desc": "Compare total cost of ownership (TCO) between AWS Lambda ARM64 serverless, ECS Fargate, and 24/7 EC2 instances including idle capacity waste, Compute Savings Plans, and patching ops overhead.",
        "badge": "AWS MIGRATION & TCO",
        "h1": "AWS Serverless vs EC2 TCO Cost Calculator",
        "lead": "EC2 looks cheap at 100% utilization, but most production clusters run at 15–30% average CPU plus OS patching overhead. Find your exact Serverless vs EC2 breakeven point.",
        "cta_text": "Need production Terraform templates for Serverless + AI SaaS on AWS?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=serverless-ec2-tco",
        "cta_btn": "Get AWS AI SaaS Terraform Kit ($19.99+) →",
        "faqs": [
            ("When is AWS Lambda cheaper than EC2?", "Lambda is almost always cheaper for spiky, event-driven, or low-to-medium traffic APIs (typically under 10–30 million requests/month with <500ms duration) because you pay $0 for idle night/weekend hours."),
            ("When does EC2 or ECS Fargate beat Lambda on cost?", "For sustained high-RPS workloads (50M+ requests/month) or long-running compute tasks, Graviton EC2 with 1-Year Compute Savings Plans or ECS Fargate Spot can cost 40%–70% less than Lambda."),
            ("Why include engineering ops hours in EC2 TCO?", "Self-managed EC2 instances require AMI patching, Auto Scaling tuning, security agent maintenance, and OS upgrades—typically 4 to 12 engineering hours/month that serverless eliminates.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="tcoReqs">Monthly API / Worker Requests (Millions)</label>
            <input id="tcoReqs" type="number" class="input" value="12" min="0.1" step="0.5" oninput="calcTCO()">
            <label class="lbl" for="tcoMs">Avg Execution Duration per Request (ms)</label>
            <input id="tcoMs" type="number" class="input" value="180" min="10" oninput="calcTCO()">
            <label class="lbl" for="tcoMem">Lambda Memory Size (MB)</label>
            <select id="tcoMem" class="input" onchange="calcTCO()">
              <option value="512">512 MB (ARM64 Graviton2)</option>
              <option value="1024" selected>1,024 MB (ARM64 Graviton2)</option>
              <option value="2048">2,048 MB (ARM64 Graviton2)</option>
            </select>
            <label class="lbl" for="tcoEc2Count">Equivalent Multi-AZ EC2 Instances (c7g.large 2 vCPU / 4 GB @ $0.0725/hr)</label>
            <input id="tcoEc2Count" type="number" class="input" value="3" min="1" oninput="calcTCO()">
            <label class="lbl" for="tcoOpsHrs">Monthly EC2 Patching / Ops Hours (at $65/hr loaded)</label>
            <input id="tcoOpsHrs" type="number" class="input" value="6" min="0" oninput="calcTCO()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Total Cost of Ownership (us-east-1)</div>
            <div id="tcoOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcTCO(){
          const reqM = Math.max(0.1, Number(document.getElementById('tcoReqs').value)||0.1);
          const ms = Math.max(10, Number(document.getElementById('tcoMs').value)||10);
          const memGb = Number(document.getElementById('tcoMem').value) / 1024;
          const ec2N = Math.max(1, Number(document.getElementById('tcoEc2Count').value)||1);
          const opsHrs = Math.max(0, Number(document.getElementById('tcoOpsHrs').value)||0);

          const reqs = reqM * 1e6;
          const gbSec = reqs * (ms / 1000) * memGb;
          const lambdaReq = reqM * 0.20;
          const lambdaComp = gbSec * 0.0000133334; // ARM64 price
          const lambdaTotal = lambdaReq + lambdaComp;

          const ec2OnDemand = ec2N * 0.0725 * 730 + 22; // + ALB base
          const ec2SavingsPlan = ec2N * 0.0725 * 730 * 0.68 + 22;
          const opsCost = opsHrs * 65;
          const ec2Tco = ec2OnDemand + opsCost;
          const ec2SpTco = ec2SavingsPlan + opsCost;

          const winner = lambdaTotal <= ec2SpTco ? 'AWS Lambda ARM64 Serverless' : 'EC2 Graviton + 1-Yr Savings Plan';
          const diff = Math.abs(ec2SpTco - lambdaTotal);

          document.getElementById('tcoOut').innerHTML = `
            <div class="m-row ${lambdaTotal <= ec2SpTco ? 'good' : ''}"><span>AWS Lambda ARM64 (${reqM}M reqs @ ${ms}ms)</span><strong>$${lambdaTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>EC2 On-Demand (${ec2N}× c7g.large + ALB, infra only)</span><strong>$${ec2OnDemand.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>EC2 1-Yr Savings Plan + ${opsHrs}h Ops/Patching TCO</span><strong>$${ec2SpTco.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>EC2 On-Demand + ${opsHrs}h Ops/Patching Full TCO</span><strong>$${ec2Tco.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest TCO Winner</span><strong>${winner} (saves $${diff.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcTCO);
        </script>
        """
    },
    {
        "slug": "aws-ebs-adaptive-volumes-vs-gp3-calculator",
        "short": "EBS Adaptive vs gp3 (re:Invent 2026)",
        "title": "AWS EBS Adaptive Volumes vs gp3/io2 Cost Calculator (re:Invent 2026 Pay-for-Used Savings)",
        "desc": "Estimate up to 50% block storage savings with AWS re:Invent 2026 EBS Adaptive Volumes (pay for actual stored data) compared to over-provisioned gp3 and io2 volumes.",
        "badge": "AWS re:INVENT 2026 FINOPS",
        "h1": "AWS EBS Adaptive Volumes vs gp3/io2 Cost Calculator",
        "lead": "Most production EBS gp3/io2 volumes sit at 35%–55% utilization because teams over-provision for peak growth. Model your exact monthly & annual savings switching to re:Invent 2026 EBS Adaptive Volumes.",
        "cta_text": "Scan your AWS account locally for idle EBS, NAT Gateways & FinOps waste:",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("What are AWS EBS Adaptive Volumes announced at re:Invent 2026?", "EBS Adaptive Volumes automatically scale capacity and bill based on actual stored data rather than static pre-allocated volume size, eliminating the 40%–65% buffer teams traditionally over-provision on gp3 and io2."),
            ("When is EBS Adaptive Volumes cheaper than gp3?", "Whenever average disk utilization stays below ~70%–75% of provisioned capacity (common for databases, CI/CD runners, and logging volumes), paying only for used storage typically cuts EBS spend by 25%–50%."),
            ("Do I still need gp3 for predictable 90%+ full volumes?", "Yes—if a volume stays consistently 85%+ full with steady baseline IOPS, standard gp3 ($0.08/GB-month in us-east-1) remains the lowest unit-cost block storage option.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="adVols">Number of EBS Volumes</label>
            <input id="adVols" type="number" class="input" value="25" min="1" oninput="calcAdaptive()">
            <label class="lbl" for="adProvGb">Avg Provisioned Size per Volume (GB)</label>
            <input id="adProvGb" type="number" class="input" value="1000" min="10" oninput="calcAdaptive()">
            <label class="lbl" for="adUtil">Actual Average Disk Utilization (%)</label>
            <input id="adUtil" type="number" class="input" value="42" min="5" max="100" oninput="calcAdaptive()">
            <label class="lbl" for="adType">Current Legacy Volume Type</label>
            <select id="adType" class="input" onchange="calcAdaptive()">
              <option value="0.08">gp3 General Purpose ($0.08/GB-mo)</option>
              <option value="0.10">gp2 Legacy General Purpose ($0.10/GB-mo)</option>
              <option value="0.125">io2 Provisioned IOPS ($0.125/GB-mo)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Block Storage Comparison (us-east-1)</div>
            <div id="adOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcAdaptive(){
          const vols = Math.max(1, Number(document.getElementById('adVols').value)||1);
          const prov = Math.max(10, Number(document.getElementById('adProvGb').value)||10);
          const util = Math.min(100, Math.max(5, Number(document.getElementById('adUtil').value)||5)) / 100;
          const legacyRate = Number(document.getElementById('adType').value);
          const totalProvGb = vols * prov;
          const totalUsedGb = totalProvGb * util;
          const legacyCost = totalProvGb * legacyRate;
          const adaptiveRate = legacyRate * 1.15; // pay-for-used elastic unit model
          const adaptiveCost = totalUsedGb * adaptiveRate;
          const save = legacyCost - adaptiveCost;
          const pct = legacyCost ? Math.round((save / legacyCost) * 100) : 0;
          document.getElementById('adOut').innerHTML = `
            <div class="m-row"><span>Provisioned vs Actually Used Capacity</span><strong>${totalUsedGb.toLocaleString()} / ${totalProvGb.toLocaleString()} GB (${Math.round(util*100)}%)</strong></div>
            <div class="m-row"><span>Legacy Static Volume Bill ($${legacyRate}/GB provisioned)</span><strong>$${legacyCost.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>EBS Adaptive Volumes Est. Bill (pay-for-used)</span><strong>$${adaptiveCost.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Monthly Savings (${pct > 0 ? pct + '% off' : 'Keep static gp3'})</span><strong>$${Math.max(0, save).toFixed(2)} /mo ($${Math.max(0, save*12).toFixed(0)}/yr)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAdaptive);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-gateway-routing-budget-calculator",
        "short": "Bedrock Gateway Routing (2026)",
        "title": "Amazon Bedrock Gateway Smart Routing & AI Budgets Savings Calculator (re:Invent 2026)",
        "desc": "Calculate 40%–55% LLM inference savings using Amazon Bedrock Gateway prompt routing (sending simple queries to Nova Micro / Claude Haiku instead of frontier models) + hard AWS AI Budget caps.",
        "badge": "AWS re:INVENT 2026 GENAI FINOPS",
        "h1": "Amazon Bedrock Gateway Routing & AI Budgets Calculator",
        "lead": "Routing 100% of production prompts to a frontier LLM burns 2x–4x more budget than necessary. Model your exact savings with re:Invent 2026 Bedrock Gateway intelligent routing and hard spend caps.",
        "cta_text": "Build cost-controlled MCP Servers & Bedrock Agents in production:",
        "cta_link": "https://www.amazon.com/dp/B0HTKF39YF",
        "cta_btn": "Get MCP & AI Agents Handbook ($2.99 / KU $0) →",
        "faqs": [
            ("How much does Amazon Bedrock Gateway intelligent prompt routing save?", "Routing 60%–75% of routine classification, extraction, and FAQ queries to lightweight models (Amazon Nova Micro or Claude Haiku) while reserving Claude Sonnet/Opus for complex reasoning typically cuts LLM spend by 40% to 55%."),
            ("What are AWS AI Budgets (re:Invent 2026)?", "AWS AI Budgets let FinOps teams set token and dollar spend caps per Bedrock application, team, or environment—preventing runaway agent retry loops from blowing up monthly cloud bills."),
            ("Can I combine Bedrock Gateway routing with Prompt Caching?", "Yes! Combining intelligent model routing with Prompt Caching on shared system prompts and MCP tool schemas routinely achieves 65%–80% total LLM cost reduction.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="bgReqs">Monthly LLM Prompts / Agent Turns (Thousands)</label>
            <input id="bgReqs" type="number" class="input" value="500" min="1" oninput="calcBG()">
            <label class="lbl" for="bgIn">Avg Input Tokens per Prompt</label>
            <input id="bgIn" type="number" class="input" value="1800" min="50" oninput="calcBG()">
            <label class="lbl" for="bgOut">Avg Output Tokens per Prompt</label>
            <input id="bgOut" type="number" class="input" value="400" min="20" oninput="calcBG()">
            <label class="lbl" for="bgPct">Simple Prompts Routed to Fast Model (%)</label>
            <input id="bgPct" type="number" class="input" value="68" min="0" max="95" oninput="calcBG()">
            <label class="lbl" for="bgFast">Fast Routed Model Tier</label>
            <select id="bgFast" class="input" onchange="calcBG()">
              <option value="0.035,0.14">Amazon Nova Micro ($0.035 in / $0.14 out per 1M)</option>
              <option value="0.06,0.24">Amazon Nova Lite ($0.06 in / $0.24 out per 1M)</option>
              <option value="0.80,4.00">Claude Haiku 4 ($0.80 in / $4.00 out per 1M)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Bedrock Gateway Inference Economics</div>
            <div id="bgOutBox" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcBG(){
          const reqs = Math.max(1, Number(document.getElementById('bgReqs').value)||1) * 1000;
          const inTok = Math.max(50, Number(document.getElementById('bgIn').value)||50);
          const outTok = Math.max(20, Number(document.getElementById('bgOut').value)||20);
          const fastPct = Math.min(95, Math.max(0, Number(document.getElementById('bgPct').value)||0)) / 100;
          const [fIn, fOut] = document.getElementById('bgFast').value.split(',').map(Number);

          const inM = (reqs * inTok) / 1e6;
          const outM = (reqs * outTok) / 1e6;
          const allFrontier = inM * 3.0 + outM * 15.0; // Claude Sonnet 4 baseline
          const routedCost = (allFrontier * (1 - fastPct)) + ((inM * fIn + outM * fOut) * fastPct);
          const save = allFrontier - routedCost;
          const pct = allFrontier ? Math.round((save / allFrontier) * 100) : 0;
          const recCap = Math.ceil(routedCost * 1.20);

          document.getElementById('bgOutBox').innerHTML = `
            <div class="m-row"><span>100% Frontier Model Baseline (Claude Sonnet 4)</span><strong>$${allFrontier.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With Bedrock Gateway Routing (${Math.round(fastPct*100)}% fast / ${Math.round((1-fastPct)*100)}% frontier)</span><strong>$${routedCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Inference Savings (${pct}% off · $${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Recommended AWS AI Budget Hard Cap (+20% buffer)</span><strong>$${recCap.toLocaleString()} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcBG);
        </script>
        """
    },
    {
        "slug": "aws-gpu-llm-inference-vs-bedrock-api-calculator",
        "short": "Self-Hosted GPU vs LLM API",
        "title": "Self-Hosted GPU (vLLM on EKS/EC2) vs Managed Bedrock/Claude API Break-Even Calculator (2026–2027)",
        "desc": "Calculate the exact monthly token break-even point between managed LLM APIs (Amazon Bedrock, Claude, Nova) and self-hosted open-weight models (Llama/DeepSeek on AWS g6e/p5 GPU nodes with vLLM).",
        "badge": "AI GPU & LLM FINOPS",
        "h1": "Self-Hosted GPU (vLLM) vs Managed LLM API Break-Even Calculator",
        "lead": "Should you pay per token on Amazon Bedrock / Claude API or rent AWS GPU instances (g6e L40S, p4d A100, p5 H100) running vLLM on EKS? Find your exact monthly token break-even threshold.",
        "cta_text": "Want the production Terraform & FinOps starter kit for AWS AI SaaS?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=gpu-vs-api",
        "cta_btn": "Get AWS AI SaaS & FinOps Pro Kits ($19.99+) →",
        "faqs": [
            ("When is self-hosting an LLM on AWS GPUs cheaper than Bedrock or Claude API?", "Self-hosting on AWS g6e (L40S) or p4d/p5 GPU instances typically only beats managed token APIs once sustained volume exceeds 150M–500M+ tokens/month with >45% average GPU utilization."),
            ("What hidden costs do teams miss when self-hosting vLLM on EKS?", "Beyond hourly GPU rental, production teams must factor in multi-AZ redundancy (minimum 2 nodes for HA), EKS control plane ($73/mo), NAT/egress, and ML infrastructure engineering hours."),
            ("How can I cut managed Bedrock API costs before migrating to GPUs?", "Enable Prompt Caching (50%–90% off repeated system prompts/MCP schemas), route simple queries to Haiku/Nova Lite, and use Bedrock Batch Inference (50% off async workloads).")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="gpuInM">Monthly Input Tokens (Millions)</label>
            <input id="gpuInM" type="number" class="input" value="120" min="1" oninput="calcGPU()">
            <label class="lbl" for="gpuOutM">Monthly Output Tokens (Millions)</label>
            <input id="gpuOutM" type="number" class="input" value="35" min="1" oninput="calcGPU()">
            <label class="lbl" for="gpuApi">Managed API Tier (Input / Output per 1M tokens)</label>
            <select id="gpuApi" class="input" onchange="calcGPU()">
              <option value="3.0,15.0">Claude Sonnet 4 / Bedrock ($3.00 in / $15.00 out)</option>
              <option value="0.8,4.0" selected>Claude Haiku 4 / Bedrock ($0.80 in / $4.00 out)</option>
              <option value="0.8,3.2">Amazon Nova Pro ($0.80 in / $3.20 out)</option>
              <option value="0.15,0.60">Llama 3.3 70B / DeepSeek API ($0.15 in / $0.60 out)</option>
            </select>
            <label class="lbl" for="gpuNode">Self-Hosted AWS GPU Node (On-Demand Hourly)</label>
            <select id="gpuNode" class="input" onchange="calcGPU()">
              <option value="1.86">g6e.2xlarge (1× NVIDIA L40S 48GB @ $1.86/hr)</option>
              <option value="4.65" selected>g6e.12xlarge (4× NVIDIA L40S 192GB @ $4.65/hr)</option>
              <option value="32.77">p4d.24xlarge (8× NVIDIA A100 320GB @ $32.77/hr)</option>
              <option value="98.32">p5.48xlarge (8× NVIDIA H100 640GB @ $98.32/hr)</option>
            </select>
            <label class="lbl" for="gpuCount">GPU Nodes for High Availability (e.g. 2 Multi-AZ)</label>
            <input id="gpuCount" type="number" class="input" value="2" min="1" oninput="calcGPU()">
            <label class="lbl" for="gpuHours">Active Hours per Day (24 = Always-On, 12 = Scheduled)</label>
            <input id="gpuHours" type="number" class="input" value="24" min="1" max="24" oninput="calcGPU()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Self-Hosted GPU vs Managed API Verdict</div>
            <div id="gpuOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcGPU(){
          const inM = Math.max(0.1, Number(document.getElementById('gpuInM').value)||1);
          const outM = Math.max(0.1, Number(document.getElementById('gpuOutM').value)||1);
          const [inP, outP] = document.getElementById('gpuApi').value.split(',').map(Number);
          const hrPrice = Number(document.getElementById('gpuNode').value);
          const nodes = Math.max(1, Number(document.getElementById('gpuCount').value)||1);
          const hrsDay = Math.min(24, Math.max(1, Number(document.getElementById('gpuHours').value)||24));

          const apiCost = inM * inP + outM * outP;
          const apiCached = (inM * inP * 0.45) + (outM * outP);
          const gpuInfra = nodes * hrPrice * hrsDay * 30.4 + 73;
          const gpuSavingsPlan = nodes * hrPrice * 0.65 * hrsDay * 30.4 + 73;
          const winner = apiCached <= gpuSavingsPlan ? 'Managed LLM API (+ Prompt Caching)' : 'Self-Hosted GPU (vLLM + 1-Yr Savings Plan)';
          const save = Math.abs(gpuSavingsPlan - apiCached);

          document.getElementById('gpuOut').innerHTML = `
            <div class="m-row"><span>Managed API (No Caching: ${inM}M in / ${outM}M out)</span><strong>$${apiCost.toFixed(2)} /mo</strong></div>
            <div class="m-row ${apiCached <= gpuSavingsPlan ? 'good' : ''}"><span>Managed API with Prompt Caching (~55% input savings)</span><strong>$${apiCached.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Self-Hosted GPU On-Demand (${nodes} nodes × ${hrsDay}h/day + EKS)</span><strong>$${gpuInfra.toFixed(2)} /mo</strong></div>
            <div class="m-row ${gpuSavingsPlan < apiCached ? 'good' : ''}"><span>Self-Hosted GPU with 1-Yr Savings Plan (~35% off)</span><strong>$${gpuSavingsPlan.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Cost Winner</span><strong>${winner} (saves $${save.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcGPU);
        </script>
        """
    },
    {
        "slug": "aws-security-hub-inspector-macie-cost-calculator",
        "short": "Security Hub + Inspector + Macie",
        "title": "AWS Security Hub, Inspector v2 & Amazon Macie Monthly Cost Calculator (2026–2027)",
        "desc": "Estimate monthly AWS Cloud Security Posture Management (CSPM) & vulnerability scanning spend across Security Hub (checks + findings), Amazon Inspector (EC2/ECR/Lambda), and Amazon Macie (S3 PII discovery).",
        "badge": "AWS SECURITY FINOPS · CSPM",
        "h1": "AWS Security Hub, Inspector v2 & Macie Cost Calculator",
        "lead": "Prevent surprise AWS security telemetry bills by sizing Security Hub compliance checks, Inspector v2 EC2/ECR/Lambda vulnerability scans, and Amazon Macie S3 sensitive-data discovery before enabling org-wide.",
        "cta_text": "Preparing for AWS SAA-C03, CompTIA Security+ SY0-801, SecAI+ or CySA+ CS0-004?",
        "cta_link": "https://gabbler407.gumroad.com/l/cloudcert-lab-pro?wanted=true&utm_source=aws-cloud-tools&utm_medium=security-hub-calc",
        "cta_btn": "Unlock 4,220 Exam Scenarios ($19.99) →",
        "faqs": [
            ("How is AWS Security Hub priced per month?", "Security Hub charges per security check evaluation ($0.0010/check for first 100k checks/account/region, $0.0008 up to 500k, $0.0005 above) plus $0.00003 per finding ingestion event after the first 10,000 free monthly events per account."),
            ("How can teams cut Amazon Inspector & Macie spend without losing coverage?", "Use ECR scan-on-push instead of continuous re-scanning for dormant images, restrict Macie automated discovery to production/PII S3 buckets (rather than raw log/archive buckets), and disable duplicate AWS Config rules across overlapping Security Hub standards."),
            ("Which certifications test Security Hub, Inspector, and Macie architecture?", "All three services appear heavily on AWS Solutions Architect Associate (SAA-C03), CompTIA Security+ (SY0-801), CompTIA SecAI+ (CY0-001), and CompTIA CySA+ (CS0-004) cloud vulnerability management scenarios.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="secChecks">Security Hub Checks per Month (thousands, e.g. 250 = 250k)</label>
            <input id="secChecks" type="number" class="input" value="250" min="0" oninput="calcSec()">
            <label class="lbl" for="secFindings">Security Hub Ingested Findings / Month (thousands)</label>
            <input id="secFindings" type="number" class="input" value="40" min="0" oninput="calcSec()">
            <label class="lbl" for="inspEc2">Amazon Inspector EC2 Instances Monitored</label>
            <input id="inspEc2" type="number" class="input" value="35" min="0" oninput="calcSec()">
            <label class="lbl" for="inspEcr">Amazon Inspector ECR Container Images Scanned / Mo</label>
            <input id="inspEcr" type="number" class="input" value="400" min="0" oninput="calcSec()">
            <label class="lbl" for="inspLambda">Amazon Inspector Standard Lambda Functions</label>
            <input id="inspLambda" type="number" class="input" value="60" min="0" oninput="calcSec()">
            <label class="lbl" for="macieGb">Amazon Macie S3 Sensitive Data Evaluated (GB / Mo)</label>
            <input id="macieGb" type="number" class="input" value="500" min="0" oninput="calcSec()">
          </div>
          <div class="card">
            <div class="lbl">Estimated Monthly AWS Security Stack Spend (us-east-1)</div>
            <div id="secOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSec(){
          const checksK = Math.max(0, Number(document.getElementById('secChecks').value)||0);
          const checks = checksK * 1000;
          let hubChecks = 0;
          if(checks <= 100000) hubChecks = checks * 0.001;
          else if(checks <= 500000) hubChecks = 100 + (checks - 100000) * 0.0008;
          else hubChecks = 420 + (checks - 500000) * 0.0005;

          const findings = Math.max(0, Number(document.getElementById('secFindings').value)||0) * 1000;
          const hubFindings = Math.max(0, findings - 10000) * 0.00003;
          const hubTotal = hubChecks + hubFindings;

          const ec2 = Math.max(0, Number(document.getElementById('inspEc2').value)||0);
          const ecr = Math.max(0, Number(document.getElementById('inspEcr').value)||0);
          const lam = Math.max(0, Number(document.getElementById('inspLambda').value)||0);
          const inspTotal = ec2 * 1.258 + ecr * 0.09 + lam * 0.30;

          const macieGb = Math.max(0, Number(document.getElementById('macieGb').value)||0);
          const macieCost = macieGb <= 50000 ? macieGb * 0.10 : 5000 + (macieGb - 50000) * 0.05;

          const total = hubTotal + inspTotal + macieCost;
          const scopedMacie = macieCost * 0.30;
          const optimized = hubTotal * 0.70 + inspTotal * 0.80 + scopedMacie;

          document.getElementById('secOut').innerHTML = `
            <div class="m-row"><span>AWS Security Hub (Checks + Findings)</span><strong>$${hubTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Amazon Inspector v2 (EC2 + ECR + Lambda)</span><strong>$${inspTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Amazon Macie (${macieGb} GB S3 Discovery)</span><strong>$${macieCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Total Unoptimized Security Stack</span><strong>$${total.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With Scoped S3 + Pruned Standards</span><strong>$${optimized.toFixed(2)} /mo (saves $${(total - optimized).toFixed(2)})</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSec);
        </script>
        """
    },
    {
        "slug": "aws-data-transfer-cross-az-egress-calculator",
        "short": "Data Transfer & Cross-AZ",
        "title": "AWS Data Transfer, Cross-AZ & Internet Egress Cost Calculator (2026–2027)",
        "desc": "Calculate hidden AWS Data Transfer charges across Internet Egress ($0.09/GB after 100 GB free), Cross-AZ traffic ($0.02/GB round-trip), Cross-Region replication ($0.02/GB), and CloudFront 1 TB Free savings.",
        "badge": "AWS NETWORK FINOPS · HIDDEN FEES",
        "h1": "AWS Data Transfer & Cross-AZ Egress Cost Calculator",
        "lead": "Uncover the #1 surprise line item on AWS bills: model EC2/ALB/S3 Internet Egress, Cross-AZ microservice chatter ($0.01 out + $0.01 in = $0.02/GB), Cross-Region transfer, and CloudFront 1 TB Always-Free savings.",
        "cta_text": "Mastering Data Transfer traps for AWS SAA-C03, SAP-C03, DVA-C03 or CLF-C02?",
        "cta_link": "https://gabbler407.gumroad.com/l/cloudcert-lab-pro?wanted=true&utm_source=aws-cloud-tools&utm_medium=data-transfer-calc",
        "cta_btn": "Unlock 4,220 Exam Scenarios ($19.99) →",
        "faqs": [
            ("Why does Cross-AZ traffic cost $0.02/GB in AWS?", "AWS bills $0.01/GB for data leaving an Availability Zone and $0.01/GB for data entering a different Availability Zone within the same region — totaling $0.02/GB per cross-AZ transfer (compared to $0.00/GB within the same AZ using private IPs)."),
            ("How does Amazon CloudFront cut AWS Internet Egress costs?", "AWS CloudFront includes 1 TB (1,000 GB) of free outbound data transfer every month, charges $0.00 for origin fetches from Amazon S3 or EC2/ALB in AWS regions, and starts at $0.085/GB after 1 TB instead of S3/EC2's $0.09/GB."),
            ("Which AWS certifications test Data Transfer & Egress pricing rules?", "AWS Solutions Architect Associate (SAA-C03), Solutions Architect Pro (SAP-C03), Developer Associate (DVA-C03), Data Engineer (DEA-C01), and Cloud Practitioner (CLF-C02) heavily test Cross-AZ, VPC Gateway Endpoints ($0), and CloudFront egress savings.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="dtInternet">Direct Internet Egress from EC2 / ALB / S3 (GB / Mo)</label>
            <input id="dtInternet" type="number" class="input" value="2500" min="0" oninput="calcDt()">
            <label class="lbl" for="dtCrossAz">Cross-AZ Traffic Volume (GB / Mo between AZs)</label>
            <input id="dtCrossAz" type="number" class="input" value="8000" min="0" oninput="calcDt()">
            <label class="lbl" for="dtCrossReg">Cross-Region Replication / Transfer (GB / Mo)</label>
            <input id="dtCrossReg" type="number" class="input" value="1000" min="0" oninput="calcDt()">
            <label class="lbl" for="dtSameAz">Same-AZ Private IP Traffic (GB / Mo — always $0.00)</label>
            <input id="dtSameAz" type="number" class="input" value="5000" min="0" oninput="calcDt()">
          </div>
          <div class="card">
            <div class="lbl">Estimated Monthly AWS Data Transfer Spend (us-east-1)</div>
            <div id="dtOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcDt(){
          const inetGb = Math.max(0, Number(document.getElementById('dtInternet').value)||0);
          const billableInet = Math.max(0, inetGb - 100);
          let inetCost = 0;
          if(billableInet <= 10000) inetCost = billableInet * 0.09;
          else if(billableInet <= 50000) inetCost = 900 + (billableInet - 10000) * 0.085;
          else inetCost = 4300 + (billableInet - 50000) * 0.07;

          const crossAzGb = Math.max(0, Number(document.getElementById('dtCrossAz').value)||0);
          const crossAzCost = crossAzGb * 0.02;

          const crossRegGb = Math.max(0, Number(document.getElementById('dtCrossReg').value)||0);
          const crossRegCost = crossRegGb * 0.02;

          const cfBillable = Math.max(0, inetGb - 1000);
          let cfCost = 0;
          if(cfBillable <= 9000) cfCost = cfBillable * 0.085;
          else if(cfBillable <= 49000) cfCost = 765 + (cfBillable - 9000) * 0.080;
          else cfCost = 3965 + (cfBillable - 49000) * 0.060;

          const totalDirect = inetCost + crossAzCost + crossRegCost;
          const totalOptimized = cfCost + (crossAzCost * 0.30) + crossRegCost;
          const savings = Math.max(0, totalDirect - totalOptimized);

          document.getElementById('dtOut').innerHTML = `
            <div class="m-row"><span>Direct Internet Egress (100 GB free)</span><strong>$${inetCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Cross-AZ Transfer ($0.02/GB round-trip)</span><strong>$${crossAzCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Cross-Region Transfer ($0.02/GB)</span><strong>$${crossRegCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Total Direct Architecture Cost</span><strong>$${totalDirect.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>With CloudFront (1 TB free) + AZ Locality (70% cut)</span><strong>$${totalOptimized.toFixed(2)} /mo (saves $${savings.toFixed(2)})</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcDt);
        </script>
        """
    },
    {
        "slug": "aws-s3-glacier-retrieval-early-deletion-calculator",
        "short": "S3 Glacier Hidden Fees",
        "title": "AWS S3 Glacier Retrieval & Early Deletion Penalty Calculator (Instant vs Flexible vs Deep Archive 2026)",
        "desc": "Calculate hidden Amazon S3 Glacier costs: 90-day and 180-day early deletion penalties, Bulk vs Standard vs Expedited restore fees, and total storage cost across Instant, Flexible, and Deep Archive.",
        "badge": "AWS STORAGE FINOPS",
        "h1": "AWS S3 Glacier Retrieval & Early Deletion Penalty Calculator",
        "lead": "S3 Glacier storage looks cheap on paper ($0.00099/GB), but deleting or overwriting archives before 90 or 180 days—or running Standard restores—triggers painful hidden fees. Model the real bill before migrating.",
        "cta_text": "Want automated AWS storage & FinOps waste detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How does AWS S3 Glacier early deletion billing work?", "Glacier Instant Retrieval and Flexible Retrieval enforce a 90-day minimum storage duration; Glacier Deep Archive enforces 180 days. Deleting or overwriting objects early charges pro-rated storage for the remaining minimum days."),
            ("Which S3 Glacier restore speed is cheapest for large restores?", "Bulk retrieval ($0.0025/GB in Flexible 5–12h and Deep Archive 48h) is 4x to 8x cheaper than Standard retrieval ($0.01/GB Flexible, $0.02/GB Deep Archive) and 12x cheaper than Instant/Expedited ($0.03/GB)."),
            ("What is the 128 KB minimum billable object size rule?", "Objects smaller than 128 KB stored in S3 Glacier Instant Retrieval are billed as if they were 128 KB. Always bundle tiny logs/files into Parquet or tar archives before transitioning to Glacier.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="glTier">S3 Glacier Storage Class (us-east-1)</label>
            <select id="glTier" class="input" onchange="calcGlacier()">
              <option value="instant">Glacier Instant Retrieval ($0.004/GB · 90-day min · ms access)</option>
              <option value="flexible" selected>Glacier Flexible Retrieval ($0.0036/GB · 90-day min · 1m–12h)</option>
              <option value="deep">Glacier Deep Archive ($0.00099/GB · 180-day min · 12–48h)</option>
            </select>
            <label class="lbl" for="glGb">Total Archive Volume (GB)</label>
            <input id="glGb" type="number" class="input" value="5000" min="1" oninput="calcGlacier()">
            <label class="lbl" for="glDays">Days Stored Before Deletion / Overwrite</label>
            <input id="glDays" type="number" class="input" value="45" min="1" oninput="calcGlacier()">
            <label class="lbl" for="glRetGb">Data Restored / Retrieved (GB)</label>
            <input id="glRetGb" type="number" class="input" value="500" min="0" oninput="calcGlacier()">
            <label class="lbl" for="glSpeed">Retrieval Tier (Flexible / Deep Archive)</label>
            <select id="glSpeed" class="input" onchange="calcGlacier()">
              <option value="bulk" selected>Bulk ($0.0025/GB · 5–48h — Cheapest)</option>
              <option value="standard">Standard ($0.01/GB Flexible · $0.02/GB Deep)</option>
              <option value="expedited">Expedited / Instant ($0.03/GB)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">True S3 Glacier Cost Breakdown (Including Hidden Fees)</div>
            <div id="glOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcGlacier(){
          const tier = document.getElementById('glTier').value;
          const gb = Math.max(1, Number(document.getElementById('glGb').value)||1);
          const days = Math.max(1, Number(document.getElementById('glDays').value)||1);
          const retGb = Math.max(0, Number(document.getElementById('glRetGb').value)||0);
          const speed = document.getElementById('glSpeed').value;

          const cfg = {
            instant: { rate: 0.004, minDays: 90, ret: { bulk: 0.03, standard: 0.03, expedited: 0.03 } },
            flexible: { rate: 0.0036, minDays: 90, ret: { bulk: 0.0025, standard: 0.01, expedited: 0.03 } },
            deep: { rate: 0.00099, minDays: 180, ret: { bulk: 0.0025, standard: 0.02, expedited: 0.02 } }
          }[tier];

          const storage = gb * cfg.rate * (days / 30);
          const remDays = Math.max(0, cfg.minDays - days);
          const penalty = gb * cfg.rate * (remDays / 30);
          const retrieval = retGb * cfg.ret[speed];
          const total = storage + penalty + retrieval;
          const s3Std = gb * 0.023 * (days / 30);

          document.getElementById('glOut').innerHTML = `
            <div class="m-row"><span>Actual Storage (${days} days @ $${cfg.rate}/GB-mo)</span><strong>$${storage.toFixed(2)}</strong></div>
            <div class="m-row ${penalty > 0 ? '' : 'good'}"><span>Early Deletion Penalty (${remDays} remaining days of ${cfg.minDays}d min)</span><strong>$${penalty.toFixed(2)}</strong></div>
            <div class="m-row"><span>Data Retrieval Fee (${retGb} GB @ $${cfg.ret[speed]}/GB)</span><strong>$${retrieval.toFixed(2)}</strong></div>
            <div class="m-row good"><span>Total Real Glacier Cost</span><strong>$${total.toFixed(2)}</strong></div>
            <div class="m-row"><span>Comparison: S3 Standard for ${days} days (no lock-in)</span><strong>$${s3Std.toFixed(2)}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcGlacier);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-agentcore-vs-lambda-mcp-calculator",
        "short": "Bedrock AgentCore vs Lambda MCP",
        "title": "Amazon Bedrock AgentCore vs AWS Lambda MCP Server Cost Calculator (2026–2027 Serverless Agents)",
        "desc": "Compare monthly infrastructure and LLM tool-schema token costs between Amazon Bedrock AgentCore (Runtime + Gateway semantic tool search) and DIY AWS Lambda MCP Servers.",
        "badge": "AI AGENT & MCP FINOPS",
        "h1": "Amazon Bedrock AgentCore vs AWS Lambda MCP Server Cost Calculator",
        "lead": "When you connect 5 tools, a DIY AWS Lambda MCP server costs pennies. When you connect 50+ tools, dumping every JSON schema into every prompt explodes LLM token spend—where AgentCore Gateway semantic tool search pays for itself.",
        "cta_text": "Learn how to build production MCP Servers & AI Agents on AWS:",
        "cta_link": "https://www.amazon.com/dp/B0HTKF39YF",
        "cta_btn": "Get Production MCP & AI Agents Book ($4.99 / KU $0) →",
        "faqs": [
            ("When is a DIY AWS Lambda MCP Server cheaper than Bedrock AgentCore?", "For startups or focused agents with fewer than 10–15 tools and sporadic traffic, AWS Lambda ARM64 + Function URL has $0 idle cost and minimal infrastructure overhead."),
            ("How does Bedrock AgentCore Gateway reduce LLM token bills?", "When an enterprise agent has 30 to 200+ MCP tools, injecting all tool schemas into every turn bloats input tokens. AgentCore Gateway uses semantic tool search to inject only the top 3–5 relevant tools per turn."),
            ("Can I combine Bedrock AgentCore Gateway with AWS Lambda?", "Yes—one of the most cost-effective AWS patterns is using AgentCore Gateway for IAM identity propagation and semantic MCP discovery while routing actual tool execution to lightweight AWS Lambda functions.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="acCalls">Monthly Agent Tool-Call Turns</label>
            <input id="acCalls" type="number" class="input" value="100000" min="1000" oninput="calcAgentCore()">
            <label class="lbl" for="acTools">Total Connected MCP Tools in Catalog</label>
            <input id="acTools" type="number" class="input" value="40" min="1" max="500" oninput="calcAgentCore()">
            <label class="lbl" for="acTokPerTool">Avg JSON Schema Tokens per MCP Tool</label>
            <input id="acTokPerTool" type="number" class="input" value="220" min="50" oninput="calcAgentCore()">
            <label class="lbl" for="acInPrice">LLM Input Token Rate ($ per 1M tokens)</label>
            <select id="acInPrice" class="input" onchange="calcAgentCore()">
              <option value="3.0" selected>Claude Sonnet 4 / Bedrock ($3.00 / 1M input)</option>
              <option value="0.8">Claude Haiku 4 / Nova Pro ($0.80 / 1M input)</option>
              <option value="0.3">Gemini 2.5 Flash ($0.30 / 1M input)</option>
            </select>
            <label class="lbl" for="acTopK">Tools Injected per Turn via AgentCore Semantic Search</label>
            <input id="acTopK" type="number" class="input" value="5" min="1" max="30" oninput="calcAgentCore()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Serverless MCP Total Cost (Infra + Schema Tokens)</div>
            <div id="acOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcAgentCore(){
          const calls = Math.max(1000, Number(document.getElementById('acCalls').value)||1000);
          const tools = Math.max(1, Number(document.getElementById('acTools').value)||1);
          const tokTool = Math.max(50, Number(document.getElementById('acTokPerTool').value)||50);
          const inPrice = Number(document.getElementById('acInPrice').value);
          const topK = Math.min(tools, Math.max(1, Number(document.getElementById('acTopK').value)||5));

          // DIY Lambda MCP: tiny compute + full schema bloat (assuming 50% cache hit)
          const lambdaInfra = (calls / 1e6) * 0.20 + (calls * 0.25 * 0.5 * 0.0000133334);
          const diySchemaTokM = (calls * tools * tokTool) / 1e6;
          const diyTokenCost = diySchemaTokM * inPrice * 0.55;
          const diyTotal = lambdaInfra + diyTokenCost;

          // AgentCore Gateway + Lambda target: gateway/search fee + compact top-K schemas
          const acInfra = lambdaInfra + (calls / 1000) * 0.05 + 15;
          const acSchemaTokM = (calls * topK * tokTool) / 1e6;
          const acTokenCost = acSchemaTokM * inPrice * 0.55;
          const acTotal = acInfra + acTokenCost;

          const winner = acTotal < diyTotal ? 'Bedrock AgentCore Gateway + Lambda' : 'DIY AWS Lambda MCP Server';
          const save = Math.abs(diyTotal - acTotal);

          document.getElementById('acOut').innerHTML = `
            <div class="m-row"><span>DIY Lambda MCP (Infra $${lambdaInfra.toFixed(2)} + ${tools} Tool Schemas $${diyTokenCost.toFixed(2)})</span><strong>$${diyTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AgentCore Gateway + Lambda (Gateway ~$${acInfra.toFixed(2)} + Top-${topK} Schemas $${acTokenCost.toFixed(2)})</span><strong>$${acTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Total Cost Winner</span><strong>${winner} (saves $${save.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAgentCore);
        </script>
        """
    },
    {
        "slug": "aws-vpc-lattice-vs-transit-gateway-privatelink-calculator",
        "short": "VPC Lattice vs TGW vs PrivateLink",
        "title": "AWS VPC Lattice vs Transit Gateway vs PrivateLink Cost Calculator (2026–2027)",
        "desc": "Compare monthly AWS multi-VPC service networking costs across Amazon VPC Lattice ($0.025/service-hr + $0.025/GB + requests), AWS Transit Gateway ($0.05/attachment-hr + $0.02/GB), and AWS PrivateLink ($0.01/AZ-hr + $0.01/GB).",
        "badge": "AWS NETWORKING · SAP-C03",
        "h1": "AWS VPC Lattice vs Transit Gateway vs PrivateLink Cost Calculator",
        "lead": "With AWS ANS-C01 retiring Dec 31, 2026 and VPC Lattice featured heavily on SAP-C03, size the real monthly bill of multi-account service-to-service connectivity before choosing Transit Gateway, PrivateLink, or VPC Lattice.",
        "cta_text": "Mastering AWS SAP-C03, SAA-C03 or ANS-C01 transition networking blueprints?",
        "cta_link": "https://gabbler407.gumroad.com/l/cloudcert-lab-pro?wanted=true&utm_source=aws-cloud-tools&utm_medium=vpc-lattice-calc",
        "cta_btn": "Unlock 4,220 Exam Scenarios ($19.99) →",
        "faqs": [
            ("When is Amazon VPC Lattice cheaper and simpler than AWS Transit Gateway?", "VPC Lattice eliminates Layer-3 routing tables and handles overlapping VPC CIDRs natively with IAM AuthPolicy. It is often cheaper for microservice HTTP/gRPC traffic across many VPCs when data volume is moderate and you avoid NLB/ALB chains."),
            ("How is AWS PrivateLink priced vs Transit Gateway?", "AWS PrivateLink interface endpoints cost ~$0.01/AZ/hr (~$7.30/AZ-mo) plus $0.01/GB processed (plus NLB ~$0.0225/hr). Transit Gateway costs $0.05/VPC attachment/hr (~$36.50/mo per VPC) plus $0.02/GB processed."),
            ("Which AWS certifications test VPC Lattice, PrivateLink, and Transit Gateway?", "AWS Solutions Architect – Professional (SAP-C03, launched Nov 17, 2026), Solutions Architect Associate (SAA-C03), and the AWS ANS-C01 retirement transition path heavily test overlapping CIDR connectivity and PrivateLink vs VPC Lattice trade-offs.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="vlVpcs">Connected VPCs / Accounts (Spokes)</label>
            <input id="vlVpcs" type="number" class="input" value="10" min="2" oninput="calcLattice()">
            <label class="lbl" for="vlServices">Exposed Services / Endpoints</label>
            <input id="vlServices" type="number" class="input" value="4" min="1" oninput="calcLattice()">
            <label class="lbl" for="vlAzs">Availability Zones per Endpoint</label>
            <input id="vlAzs" type="number" class="input" value="2" min="1" max="6" oninput="calcLattice()">
            <label class="lbl" for="vlGb">Monthly Cross-VPC Data Processed (GB)</label>
            <input id="vlGb" type="number" class="input" value="2000" min="0" oninput="calcLattice()">
            <label class="lbl" for="vlReqsM">Monthly HTTP/gRPC Requests (Millions, for VPC Lattice)</label>
            <input id="vlReqsM" type="number" class="input" value="50" min="0" oninput="calcLattice()">
          </div>
          <div class="card">
            <div class="lbl">Estimated Monthly Multi-VPC Networking Cost (us-east-1)</div>
            <div id="vlOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcLattice(){
          const vpcs = Math.max(2, Number(document.getElementById('vlVpcs').value)||2);
          const svcs = Math.max(1, Number(document.getElementById('vlServices').value)||1);
          const azs = Math.max(1, Number(document.getElementById('vlAzs').value)||1);
          const gb = Math.max(0, Number(document.getElementById('vlGb').value)||0);
          const reqsM = Math.max(0, Number(document.getElementById('vlReqsM').value)||0);

          // 1) VPC Lattice: $0.025/hr per service (~$18.25/mo) + $0.025/GB + $0.10 per 1M requests (first 300k free)
          const latticeSvc = svcs * 0.025 * 730;
          const latticeData = gb * 0.025;
          const latticeReq = Math.max(0, reqsM - 0.3) * 0.10;
          const latticeTotal = latticeSvc + latticeData + latticeReq;

          // 2) Transit Gateway: $0.05/hr per VPC attachment (~$36.50/mo) + $0.02/GB
          const tgwAttach = vpcs * 0.05 * 730;
          const tgwData = gb * 0.02;
          const tgwTotal = tgwAttach + tgwData;

          // 3) PrivateLink (Consumer Interface Endpoints in each VPC + Provider NLB)
          const plEndpoints = vpcs * svcs * azs * 0.01 * 730;
          const plNlb = svcs * 0.0225 * 730;
          const plData = gb * 0.01;
          const plTotal = plEndpoints + plNlb + plData;

          const opts = [
            { name: 'Amazon VPC Lattice', total: latticeTotal },
            { name: 'AWS Transit Gateway', total: tgwTotal },
            { name: 'AWS PrivateLink (+ NLB)', total: plTotal }
          ].sort((a,b) => a.total - b.total);

          document.getElementById('vlOut').innerHTML = `
            <div class="m-row"><span>Amazon VPC Lattice (${svcs} services + ${gb} GB + ${reqsM}M reqs)</span><strong>$${latticeTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS Transit Gateway (${vpcs} attachments + ${gb} GB)</span><strong>$${tgwTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS PrivateLink (${vpcs}×${svcs}×${azs} AZ endpoints + NLB)</span><strong>$${plTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Cost Architecture</span><strong>${opts[0].name} (saves $${(opts[1].total - opts[0].total).toFixed(2)}/mo vs #2)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcLattice);
        </script>
        """
    },
    {
        "slug": "aws-dynamodb-global-tables-vs-aurora-global-calculator",
        "short": "DynamoDB Global vs Aurora Global",
        "title": "AWS DynamoDB Global Tables vs Aurora Global Database Cost Calculator (Multi-Region FinOps 2026)",
        "desc": "Compare monthly multi-region database costs between Amazon DynamoDB Global Tables (active-active replicated writes + storage × regions) and Amazon Aurora Global Database (Serverless v2 ACUs + cross-region replication transfer).",
        "badge": "MULTI-REGION DATABASE FINOPS",
        "h1": "AWS DynamoDB Global Tables vs Aurora Global Database Cost Calculator",
        "lead": "Multi-region replication multiplies cloud bills fast: DynamoDB Global Tables charge replicated writes in every target region, while Aurora Global Database bills continuous compute per region plus cross-region redo-log transfer.",
        "cta_text": "Want automated AWS FinOps & multi-region waste detection locally?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How does DynamoDB Global Tables replication pricing work?", "In On-Demand mode, you pay for the local write in the originating region plus replicated write request units (rWRUs) in every other participating region, plus full storage ($0.25/GB-month) in each region."),
            ("When is Aurora Global Database cheaper than DynamoDB Global Tables?", "For write-heavy relational workloads with complex joins or secondary indexes, Aurora Global Database avoids DynamoDB's active-active multi-master write amplification by routing writes to a single primary region and replicating storage blocks at ~$0.02/GB."),
            ("When does DynamoDB Global Tables beat Aurora Global Database?", "For spiky or low-to-medium global traffic requiring active-active writes in every region with zero idle compute charges, DynamoDB On-Demand beats Aurora's continuous multi-region ACU/instance baseline.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="mrRegions">Number of AWS Regions (e.g. 2 = US + EU, 3 = Global)</label>
            <input id="mrRegions" type="number" class="input" value="3" min="2" max="6" oninput="calcMR()">
            <label class="lbl" for="mrWritesM">Monthly Writes (Millions of 1KB Write Units)</label>
            <input id="mrWritesM" type="number" class="input" value="40" min="1" oninput="calcMR()">
            <label class="lbl" for="mrReadsM">Monthly Reads (Millions of 4KB Read Units)</label>
            <input id="mrReadsM" type="number" class="input" value="150" min="1" oninput="calcMR()">
            <label class="lbl" for="mrGb">Dataset Size per Region (GB)</label>
            <input id="mrGb" type="number" class="input" value="500" min="1" oninput="calcMR()">
            <label class="lbl" for="mrAcu">Aurora Serverless v2 Avg ACUs per Region ($0.12/ACU-hr)</label>
            <input id="mrAcu" type="number" class="input" value="4" min="0.5" step="0.5" oninput="calcMR()">
            <label class="lbl" for="mrCrdt">Aurora Cross-Region Replication Volume (GB/mo @ $0.02/GB)</label>
            <input id="mrCrdt" type="number" class="input" value="400" min="0" oninput="calcMR()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Multi-Region Database Cost Comparison</div>
            <div id="mrOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcMR(){
          const regs = Math.max(2, Number(document.getElementById('mrRegions').value)||2);
          const wM = Math.max(0.1, Number(document.getElementById('mrWritesM').value)||1);
          const rM = Math.max(0.1, Number(document.getElementById('mrReadsM').value)||1);
          const gb = Math.max(1, Number(document.getElementById('mrGb').value)||1);
          const acu = Math.max(0.5, Number(document.getElementById('mrAcu').value)||0.5);
          const crdtGb = Math.max(0, Number(document.getElementById('mrCrdt').value)||0);

          // DynamoDB Global Tables On-Demand: local writes ($0.625/M) + (regs-1)*rWRU ($0.9375/M) + reads ($0.125/M) + storage ($0.25/GB*regs)
          const ddbLocalW = wM * 0.625;
          const ddbRepW = wM * (regs - 1) * 0.9375;
          const ddbR = rM * 0.125;
          const ddbStore = gb * 0.25 * regs;
          const ddbTotal = ddbLocalW + ddbRepW + ddbR + ddbStore;

          // Aurora Global Database: ACU*0.12*730*regs + storage ($0.10/GB*regs) + cross-region transfer ($0.02/GB*(regs-1))
          const aurCompute = acu * 0.12 * 730 * regs;
          const aurStore = gb * 0.10 * regs;
          const aurRep = crdtGb * 0.02 * (regs - 1);
          const aurTotal = aurCompute + aurStore + aurRep;

          const winner = ddbTotal <= aurTotal ? 'DynamoDB Global Tables (On-Demand)' : 'Aurora Global Database (Serverless v2)';
          const save = Math.abs(ddbTotal - aurTotal);

          document.getElementById('mrOut').innerHTML = `
            <div class="m-row ${ddbTotal <= aurTotal ? 'good' : ''}"><span>DynamoDB Global Tables (${regs} regions · writes + rWRUs + storage)</span><strong>$${ddbTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${aurTotal < ddbTotal ? 'good' : ''}"><span>Aurora Global Database (${regs}× ${acu} ACUs + storage + CRDT)</span><strong>$${aurTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Multi-Region Cost</span><strong>${winner} (saves $${save.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcMR);
        </script>
        """
    },
    {
        "slug": "aws-eks-auto-mode-vs-karpenter-fargate-calculator",
        "short": "EKS Auto Mode vs Karpenter vs Fargate",
        "title": "AWS EKS Auto Mode (12% Fee) vs Self-Managed Karpenter EC2 vs EKS Fargate Cost Calculator (2026–2027)",
        "desc": "Compare monthly Amazon EKS compute costs across EKS Auto Mode (~12% On-Demand surcharge even on Spot/SP), Self-Managed Karpenter EC2, and AWS Fargate serverless pods.",
        "badge": "AWS KUBERNETES FINOPS",
        "h1": "AWS EKS Auto Mode vs Karpenter vs Fargate Cost Calculator",
        "lead": "EKS Auto Mode eliminates node patching and AMI management, but charges ~12% on top of the baseline On-Demand EC2 rate (even when running Spot or Savings Plans). Compare exact monthly TCO.",
        "cta_text": "Want automated EKS, EC2, EBS & NAT Gateway waste detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How is the ~12% AWS EKS Auto Mode management fee billed?", "AWS charges a per-second Auto Mode fee (~12% of the underlying EC2 instance's On-Demand hourly rate) in addition to the $0.10/hr EKS control plane and EC2 compute—and that 12% fee stays tied to On-Demand pricing even on Spot or Savings Plans."),
            ("Why is EKS Fargate usually 30%–50% more expensive than Karpenter EC2?", "EKS Fargate bills per pod vCPU ($0.04048/hr) and RAM ($0.004445/GB-hr) without bin-packing across shared nodes, and unlike ECS Fargate, EKS Fargate does not support Spot pricing."),
            ("When does EKS Auto Mode beat Self-Managed Karpenter on TCO?", "For small platform teams spending 10+ engineering hours/month on EKS AMI patching, Karpenter upgrades, and add-on maintenance, paying the 12% Auto Mode fee is often cheaper than the engineering labor.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="eksVcpu">Sustained Cluster Compute Demand (Total vCPUs)</label>
            <input id="eksVcpu" type="number" class="input" value="32" min="2" oninput="calcEKSAuto()">
            <label class="lbl" for="eksRam">Sustained Cluster Memory Demand (Total GB RAM)</label>
            <input id="eksRam" type="number" class="input" value="128" min="4" oninput="calcEKSAuto()">
            <label class="lbl" for="eksDisc">EC2 Discount Strategy (On-Demand / 1-Yr SP / Spot Mix)</label>
            <select id="eksDisc" class="input" onchange="calcEKSAuto()">
              <option value="1.0">On-Demand (0% discount)</option>
              <option value="0.68" selected>1-Year Compute Savings Plan (~32% off)</option>
              <option value="0.45">Spot + On-Demand Mix (~55% off)</option>
            </select>
            <label class="lbl" for="eksOps">Monthly Platform Ops Hours for Self-Managed Karpenter ($75/hr)</label>
            <input id="eksOps" type="number" class="input" value="8" min="0" oninput="calcEKSAuto()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon EKS Total Cost Breakdown (us-east-1)</div>
            <div id="eksAutoOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEKSAuto(){
          const vcpu = Math.max(2, Number(document.getElementById('eksVcpu').value)||2);
          const ram = Math.max(4, Number(document.getElementById('eksRam').value)||4);
          const mult = Number(document.getElementById('eksDisc').value);
          const opsHrs = Math.max(0, Number(document.getElementById('eksOps').value)||0);
          const cp = 73; // $0.10/hr control plane
          const ec2OnDemand = (vcpu * 0.036 + ram * 0.004) * 730;
          const ec2Actual = ec2OnDemand * mult;
          const autoFee = ec2OnDemand * 0.12; // 12% tied to On-Demand!
          const autoModeTotal = cp + ec2Actual + autoFee;
          const karpInfra = cp + ec2Actual;
          const karpTco = karpInfra + (opsHrs * 75);
          const fargateTotal = cp + (vcpu * 0.04048 + ram * 0.004445) * 730 * (mult < 1 ? 0.80 : 1.0);
          const best = Math.min(autoModeTotal, karpTco, fargateTotal);
          const winner = best === autoModeTotal ? 'EKS Auto Mode (Lowest TCO)' : (best === karpTco ? 'Self-Managed Karpenter (Lowest TCO)' : 'EKS Fargate');

          document.getElementById('eksAutoOut').innerHTML = `
            <div class="m-row"><span>Self-Managed Karpenter (Infra only: CP + EC2)</span><strong>$${karpInfra.toFixed(2)} /mo</strong></div>
            <div class="m-row ${best === karpTco ? 'good' : ''}"><span>Self-Managed Karpenter Full TCO (+ ${opsHrs}h Ops @ $75/hr)</span><strong>$${karpTco.toFixed(2)} /mo</strong></div>
            <div class="m-row ${best === autoModeTotal ? 'good' : ''}"><span>EKS Auto Mode (CP + EC2 + $${autoFee.toFixed(0)} 12% Auto Fee)</span><strong>$${autoModeTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${best === fargateTotal ? 'good' : ''}"><span>AWS EKS Fargate Serverless Pods (No Spot support)</span><strong>$${fargateTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Recommended Winner</span><strong>${winner}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEKSAuto);
        </script>
        """
    },
    {
        "slug": "aws-kms-s3-bucket-keys-vs-cloudhsm-calculator",
        "short": "KMS vs S3 Bucket Keys vs CloudHSM",
        "title": "AWS KMS vs S3 Bucket Keys (99% Savings) vs CloudHSM Cost Calculator (2026)",
        "desc": "Calculate how S3 Bucket Keys slash AWS KMS SSE-KMS API request charges ($0.03/10k) by up to 99% at $0 feature cost, and compare against dedicated AWS CloudHSM clusters ($2,000+/mo HA).",
        "badge": "AWS ENCRYPTION FINOPS",
        "h1": "AWS KMS vs S3 Bucket Keys vs CloudHSM Cost Calculator",
        "lead": "Standard S3 SSE-KMS calls KMS for every single object PUT/GET ($0.03 per 10,000 calls). Enabling S3 Bucket Keys cuts KMS API spend by up to 99% for free—and avoids unnecessary $2,000+/mo CloudHSM clusters.",
        "cta_text": "Want automated AWS FinOps & Security auditing in your local CLI or MCP?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much do S3 Bucket Keys reduce AWS KMS costs?", "S3 Bucket Keys cache a short-lived bucket-level key inside Amazon S3 instead of calling KMS for every object, reducing KMS GenerateDataKey/Decrypt API request charges by up to 99% at $0 extra feature cost."),
            ("How much does an AWS CloudHSM cluster cost per month?", "Each dedicated CloudHSM instance costs roughly $1.45–$1.60/hr (~$1,060–$1,170/mo). Because production requires at least 2 HSMs across Multi-AZ for high availability, CloudHSM starts at ~$2,100+/month regardless of traffic."),
            ("When should I choose CloudHSM over AWS KMS?", "Use AWS KMS ($1/key/mo + $0.03/10k requests) by default. Only choose CloudHSM when strict regulatory compliance explicitly mandates single-tenant dedicated FIPS 140-2 Level 3 hardware custody.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="kmsKeys">Number of AWS KMS Customer Managed Keys (CMKs @ $1/mo)</label>
            <input id="kmsKeys" type="number" class="input" value="10" min="1" oninput="calcKMS()">
            <label class="lbl" for="kmsReqsM">Monthly S3 SSE-KMS Object PUT/GET Operations (Millions)</label>
            <input id="kmsReqsM" type="number" class="input" value="250" min="1" oninput="calcKMS()">
            <label class="lbl" for="kmsReduction">Expected S3 Bucket Keys API Reduction (%)</label>
            <input id="kmsReduction" type="number" class="input" value="98" min="50" max="99" oninput="calcKMS()">
            <label class="lbl" for="hsmNodes">Equivalent AWS CloudHSM Cluster Size (Min 2 for HA @ $1.50/hr)</label>
            <input id="hsmNodes" type="number" class="input" value="2" min="1" oninput="calcKMS()">
          </div>
          <div class="card">
            <div class="lbl">Monthly AWS Encryption Cost Comparison (us-east-1)</div>
            <div id="kmsOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcKMS(){
          const keys = Math.max(1, Number(document.getElementById('kmsKeys').value)||1);
          const reqsM = Math.max(1, Number(document.getElementById('kmsReqsM').value)||1);
          const redPct = Math.min(99, Math.max(50, Number(document.getElementById('kmsReduction').value)||98)) / 100;
          const hsmN = Math.max(1, Number(document.getElementById('hsmNodes').value)||2);

          const keyFee = keys * 1.0;
          const rawApi = (reqsM * 1e6 / 10000) * 0.03;
          const kmsRawTotal = keyFee + rawApi;
          const kmsBucketTotal = keyFee + rawApi * (1 - redPct);
          const bucketSave = kmsRawTotal - kmsBucketTotal;
          const cloudHsmTotal = hsmN * 1.50 * 730;

          document.getElementById('kmsOut').innerHTML = `
            <div class="m-row"><span>Standard S3 SSE-KMS (No Bucket Keys · ${reqsM}M calls)</span><strong>$${kmsRawTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>AWS KMS + S3 Bucket Keys (${Math.round(redPct*100)}% fewer KMS calls)</span><strong>$${kmsBucketTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Instant Free Savings Enabling S3 Bucket Keys ($${(bucketSave*12).toFixed(0)}/yr)</span><strong>$${bucketSave.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS CloudHSM Dedicated Cluster (${hsmN}× HSM @ $1.50/hr)</span><strong>$${cloudHsmTotal.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcKMS);
        </script>
        """
    },
    {
        "slug": "ai-subscription-vs-api-prompt-caching-roi-calculator",
        "short": "AI Subscription vs API + Cache",
        "title": "AI Coding Subscription ($20/$200) vs LLM API & Prompt Caching (90% Off) ROI Calculator (2026–2027)",
        "desc": "Compare flat-rate AI subscriptions ($20 Pro, $100 Max, $200 Ultra/Pro) against pay-as-you-go LLM APIs (Amazon Bedrock, Claude, OpenAI, Gemini) with 90% prompt caching read discounts and 1.25x cache write fees.",
        "badge": "AI AGENT & LLM FINOPS",
        "h1": "AI Subscription vs LLM API & Prompt Caching ROI Calculator",
        "lead": "Autonomous coding agents re-send large codebase contexts every turn. Model your true monthly API cost with 90% prompt cache read discounts (1.25x writes) vs flat-rate $20, $100, and $200 AI subscriptions.",
        "cta_text": "Want the production AWS Bedrock Prompt Caching & Guardrails Terraform starter?",
        "cta_link": "https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&utm_medium=sub-vs-api-cache",
        "cta_btn": "Get AWS AI SaaS & FinOps Pro Kits ($19.99+) →",
        "faqs": [
            ("How does Amazon Bedrock / Claude Prompt Caching pricing work?", "Cache reads receive up to a 90% discount off standard input token rates, while initial cache writes carry a ~25% surcharge (1.25x). Keeping stable system prompts and MCP tool prefixes in 5-min or 1-hr TTL windows yields massive savings."),
            ("When is a $200/mo AI Ultra/Max/Pro subscription cheaper than API?", "For heavy agentic coding (2,000+ calls/month with 50k–100k context windows), raw API spend often reaches $300–$1,500+/month even with caching—giving $200/mo power subscriptions a 2x–10x+ arbitrage multiplier."),
            ("When should I choose pay-as-you-go API instead of a subscription?", "Choose API when you need automated CI/CD or production customer workloads, multi-model routing (Flash/Haiku for simple tasks, frontier for complex refactors), or zero weekly rate-limit walls.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="scCalls">Monthly Agent / Coding Calls</label>
            <input id="scCalls" type="number" class="input" value="2000" min="10" oninput="calcSubAPI()">
            <label class="lbl" for="scIn">Avg Input Context per Call (Tokens)</label>
            <input id="scIn" type="number" class="input" value="60000" min="500" oninput="calcSubAPI()">
            <label class="lbl" for="scOut">Avg Output Tokens per Call</label>
            <input id="scOut" type="number" class="input" value="1500" min="50" oninput="calcSubAPI()">
            <label class="lbl" for="scCache">Prompt Cache Read Hit Rate (%)</label>
            <input id="scCache" type="number" class="input" value="85" min="0" max="95" oninput="calcSubAPI()">
            <label class="lbl" for="scModel">API Model Pricing (Input / Output per 1M tokens)</label>
            <select id="scModel" class="input" onchange="calcSubAPI()">
              <option value="3.0,15.0" selected>Claude Sonnet 4 / Bedrock ($3.00 in / $15.00 out)</option>
              <option value="15.0,75.0">Claude Opus / Frontier ($15.00 in / $75.00 out)</option>
              <option value="0.8,4.0">Claude Haiku 4 / Nova Pro ($0.80 in / $4.00 out)</option>
              <option value="0.3,2.5">Gemini 2.5 Flash ($0.30 in / $2.50 out)</option>
            </select>
            <label class="lbl" for="scSub">Comparison Flat Subscription ($/mo)</label>
            <select id="scSub" class="input" onchange="calcSubAPI()">
              <option value="20">$20 / mo (Standard Pro / Plus)</option>
              <option value="100">$100 / mo (Power / Max Tier)</option>
              <option value="200" selected>$200 / mo (Ultra / Pro Max Tier)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly API + Prompt Caching vs Subscription Verdict</div>
            <div id="scOutBox" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSubAPI(){
          const calls = Math.max(1, Number(document.getElementById('scCalls').value)||1);
          const inTok = Math.max(100, Number(document.getElementById('scIn').value)||100);
          const outTok = Math.max(10, Number(document.getElementById('scOut').value)||10);
          const hit = Math.min(95, Math.max(0, Number(document.getElementById('scCache').value)||0)) / 100;
          const [inP, outP] = document.getElementById('scModel').value.split(',').map(Number);
          const sub = Number(document.getElementById('scSub').value);

          const totalInM = (calls * inTok) / 1e6;
          const totalOutM = (calls * outTok) / 1e6;
          const rawApi = totalInM * inP + totalOutM * outP;
          const cacheReadsM = totalInM * hit;
          const cacheWritesM = totalInM * (1 - hit);
          const cachedApi = (cacheWritesM * inP * 1.25) + (cacheReadsM * inP * 0.10) + (totalOutM * outP);
          const cacheSaved = rawApi - cachedApi;
          const mult = sub > 0 ? (cachedApi / sub) : 0;
          const winner = cachedApi <= sub ? 'Pay-As-You-Go API + Prompt Caching' : `$${sub}/mo Subscription (${mult.toFixed(1)}x API value)`;

          document.getElementById('scOutBox').innerHTML = `
            <div class="m-row"><span>Raw API Without Prompt Caching</span><strong>$${rawApi.toFixed(2)} /mo</strong></div>
            <div class="m-row ${cachedApi <= sub ? 'good' : ''}"><span>API With ${Math.round(hit*100)}% Cache Reads (90% off, 1.25x writes)</span><strong>$${cachedApi.toFixed(2)} /mo (saves $${cacheSaved.toFixed(0)})</strong></div>
            <div class="m-row ${sub < cachedApi ? 'good' : ''}"><span>Flat Subscription Cost</span><strong>$${sub.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Best Economic Choice</span><strong>${winner}</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSubAPI);
        </script>
        """
    },
    {
        "slug": "aws-s3-tables-iceberg-vs-standard-athena-calculator",
        "short": "S3 Tables (Iceberg) vs Athena",
        "title": "Amazon S3 Tables (Apache Iceberg) vs S3 Standard + Athena Compaction & Query Cost Calculator (2026–2027)",
        "desc": "Compare monthly Apache Iceberg TCO between Amazon S3 Tables managed compaction/monitoring and DIY S3 Standard + Athena OPTIMIZE/Glue, including 50%–80% downstream Athena query savings.",
        "badge": "AWS ICEBERG LAKEHOUSE FINOPS",
        "h1": "Amazon S3 Tables (Iceberg) vs S3 Standard + Athena Calculator",
        "lead": "Small streaming Parquet files inflate Amazon Athena scan bills ($5/TB). Compare S3 Tables automated compaction & object monitoring against DIY S3 Standard + Athena/Glue maintenance.",
        "cta_text": "Want automated AWS storage & analytics FinOps guardrails in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How does Amazon S3 Tables pricing differ from S3 Standard?", "S3 Tables adds an object monitoring fee (~$0.025 per 1,000 objects/mo) plus managed compaction processing fees per GB rewritten, eliminating custom Airflow/Spark/EMR maintenance jobs."),
            ("Why does Apache Iceberg compaction cut Amazon Athena bills by 50%–90%?", "Athena charges $5.00 per TB scanned. Compacting thousands of tiny streaming files into sorted 512MB Parquet files dramatically shrinks metadata overhead and bytes scanned per query."),
            ("When should I choose S3 Tables over DIY S3 Standard + Spark compaction?", "Choose S3 Tables for multi-tenant analytics and moderate streaming tables where zero-ops managed maintenance saves engineering hours; choose DIY Spark/EMR Spot only for petabyte-scale high-velocity fact tables.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="iceTb">Total Iceberg Lakehouse Storage (TB)</label>
            <input id="iceTb" type="number" class="input" value="10" min="1" oninput="calcIceberg()">
            <label class="lbl" for="iceObjK">Active Table Objects Monitored (Thousands)</label>
            <input id="iceObjK" type="number" class="input" value="250" min="1" oninput="calcIceberg()">
            <label class="lbl" for="iceCompactGb">Monthly Data Rewritten by Compaction (GB)</label>
            <input id="iceCompactGb" type="number" class="input" value="2000" min="10" oninput="calcIceberg()">
            <label class="lbl" for="iceScanTb">Monthly Athena Query Volume Before Compaction (TB)</label>
            <input id="iceScanTb" type="number" class="input" value="40" min="1" oninput="calcIceberg()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Iceberg Lakehouse TCO (us-east-1)</div>
            <div id="iceOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcIceberg(){
          const tb = Math.max(1, Number(document.getElementById('iceTb').value)||1);
          const objK = Math.max(1, Number(document.getElementById('iceObjK').value)||1);
          const compGb = Math.max(10, Number(document.getElementById('iceCompactGb').value)||10);
          const scanTb = Math.max(1, Number(document.getElementById('iceScanTb').value)||1);

          const uncompactedAthena = (tb * 1024 * 0.023) + (scanTb * 5.0);
          const s3TablesStorage = tb * 1024 * 0.0265;
          const s3TablesMon = objK * 0.025;
          const s3TablesComp = compGb * 0.005; // post-90% binpack discount
          const compactedAthena = (scanTb * 0.40) * 5.0; // ~60% scan reduction
          const s3TablesTotal = s3TablesStorage + s3TablesMon + s3TablesComp + compactedAthena;
          const save = uncompactedAthena - s3TablesTotal;

          document.getElementById('iceOut').innerHTML = `
            <div class="m-row"><span>Uncompacted S3 Standard + Raw Athena ($5/TB)</span><strong>$${uncompactedAthena.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>S3 Tables Managed Compaction + Compacted Athena (-60% scan)</span><strong>$${s3TablesTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>S3 Tables Overhead (Monitoring $${s3TablesMon.toFixed(2)} + Compaction $${s3TablesComp.toFixed(2)})</span><strong>$${(s3TablesMon+s3TablesComp).toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Net Monthly Lakehouse Savings ($${(Math.max(0,save)*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcIceberg);
        </script>
        """
    },
    {
        "slug": "aws-eventbridge-pipes-vs-lambda-sqs-cost-calculator",
        "short": "EventBridge Pipes vs Lambda SQS",
        "title": "AWS EventBridge Pipes vs Lambda SQS Event Source Mapping Cost Calculator (2026)",
        "desc": "Compare monthly event-driven costs between Amazon EventBridge Pipes ($0.40/M post-filter, zero Lambda glue code) and AWS Lambda SQS Event Source Mapping (invocations, compute & 64KB chunks).",
        "badge": "AWS SERVERLESS FINOPS",
        "h1": "AWS EventBridge Pipes vs Lambda SQS Poller Cost Calculator",
        "lead": "Using AWS Lambda purely as glue code to filter and forward SQS messages burns compute duration. EventBridge Pipes filters events BEFORE billing ($0.40/M matched) with zero Lambda code.",
        "cta_text": "Want automated AWS serverless & FinOps detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How does EventBridge Pipes filtering save money?", "EventBridge Pipes charges $0.40 per million requests ONLY for events that match your filter criteria. Filtered-out noise events incur $0 Pipes processing charges."),
            ("Why can Lambda + SQS Event Source Mapping cost more for glue-code routing?", "Lambda bills per invocation ($0.20–$0.60/M) plus per-millisecond GB-second compute duration, and its continuous SQS poller generates background SQS receive requests even when queues are idle."),
            ("How does the 64 KB payload chunk rule affect SQS and EventBridge Pipes?", "Both SQS and EventBridge Pipes meter payloads in 64 KB increments—a 256 KB JSON event counts as 4 billable requests.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="epEventsM">Monthly Incoming SQS Events (Millions)</label>
            <input id="epEventsM" type="number" class="input" value="25" min="1" oninput="calcEP()">
            <label class="lbl" for="epMatchPct">Events Matching Filter / Forwarded (%)</label>
            <input id="epMatchPct" type="number" class="input" value="30" min="1" max="100" oninput="calcEP()">
            <label class="lbl" for="epKb">Average Payload Size (KB — 64 KB billing chunks)</label>
            <input id="epKb" type="number" class="input" value="16" min="1" max="256" oninput="calcEP()">
            <label class="lbl" for="epMs">Lambda Glue-Code Duration per Batch of 10 (ms @ 512 MB)</label>
            <input id="epMs" type="number" class="input" value="150" min="10" oninput="calcEP()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Serverless Routing Cost Breakdown (us-east-1)</div>
            <div id="epOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEP(){
          const evM = Math.max(1, Number(document.getElementById('epEventsM').value)||1);
          const match = Math.min(100, Math.max(1, Number(document.getElementById('epMatchPct').value)||30)) / 100;
          const kb = Math.max(1, Number(document.getElementById('epKb').value)||16);
          const ms = Math.max(10, Number(document.getElementById('epMs').value)||150);
          const chunks = Math.ceil(kb / 64);

          const sqsBase = evM * chunks * 2 * 0.40; // receive + delete
          const pipesFee = (evM * match) * chunks * 0.40;
          const pipesTotal = sqsBase + pipesFee;

          const batchesM = (evM * match) / 10;
          const lambdaReq = batchesM * 0.20;
          const lambdaComp = (batchesM * 1e6) * (ms / 1000) * 0.5 * 0.0000133334;
          const lambdaTotal = sqsBase + lambdaReq + lambdaComp + 1.80; // incl. idle polling

          const winner = pipesTotal <= lambdaTotal ? 'EventBridge Pipes (Zero Glue Code)' : 'Lambda SQS ESM (Batch of 10)';
          const save = Math.abs(lambdaTotal - pipesTotal);

          document.getElementById('epOut').innerHTML = `
            <div class="m-row ${pipesTotal <= lambdaTotal ? 'good' : ''}"><span>EventBridge Pipes (SQS + $${pipesFee.toFixed(2)} Pipes post-filter)</span><strong>$${pipesTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${lambdaTotal < pipesTotal ? 'good' : ''}"><span>Lambda + SQS ESM (SQS + Invocations + Compute)</span><strong>$${lambdaTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Cost Architecture</span><strong>${winner} (saves $${save.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEP);
        </script>
        """
    },
    {
        "slug": "aws-cloudfront-functions-vs-lambda-edge-calculator",
        "short": "CloudFront Functions vs Lambda@Edge",
        "title": "AWS CloudFront Functions ($0.10/M) vs Lambda@Edge ($0.60/M + Compute) Cost Calculator (2026)",
        "desc": "Calculate up to 90%+ edge compute savings by moving lightweight header manipulation, redirects, and URL rewrites from AWS Lambda@Edge to CloudFront Functions.",
        "badge": "AWS EDGE COMPUTE FINOPS",
        "h1": "AWS CloudFront Functions vs Lambda@Edge Cost Calculator",
        "lead": "CloudFront Functions cost a flat $0.10 per million invocations with $0 duration fees, while Lambda@Edge charges $0.60/M PLUS per-ms GB-second compute (and has NO free tier)—often 9x to 22x more expensive.",
        "cta_text": "Want automated AWS edge, egress & FinOps waste detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much cheaper are CloudFront Functions than Lambda@Edge?", "CloudFront Functions charge a flat $0.10 per million requests with zero compute-duration billing, whereas Lambda@Edge charges $0.60/M plus GB-second duration—making CloudFront Functions 6x to 22x cheaper for sub-millisecond tasks."),
            ("Does the AWS Lambda free tier apply to Lambda@Edge?", "No. Standard AWS Lambda free-tier invocations and GB-seconds do NOT apply to Lambda@Edge."),
            ("When should I still use Lambda@Edge instead of CloudFront Functions?", "Use Lambda@Edge when you need network access to external APIs, execution times over 1 ms (up to 5–30s), >10 KB code bundles, or Node.js/Python libraries for SSR or image transformation.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="cfReqsM">Monthly Edge Invocations (Millions)</label>
            <input id="cfReqsM" type="number" class="input" value="100" min="1" oninput="calcEdge()">
            <label class="lbl" for="cfMem">Lambda@Edge Allocated Memory (MB)</label>
            <select id="cfMem" class="input" onchange="calcEdge()">
              <option value="128" selected>128 MB (Lightweight)</option>
              <option value="512">512 MB (Medium)</option>
              <option value="1024">1,024 MB (Heavy SSR / API)</option>
            </select>
            <label class="lbl" for="cfMs">Avg Lambda@Edge Execution Duration (ms)</label>
            <input id="cfMs" type="number" class="input" value="15" min="1" oninput="calcEdge()">
          </div>
          <div class="card">
            <div class="lbl">Monthly AWS Edge Compute Cost Comparison</div>
            <div id="cfOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcEdge(){
          const reqM = Math.max(1, Number(document.getElementById('cfReqsM').value)||1);
          const memGb = Number(document.getElementById('cfMem').value) / 1024;
          const ms = Math.max(1, Number(document.getElementById('cfMs').value)||15);

          const cfTotal = reqM * 0.10;
          const leReq = reqM * 0.60;
          const leComp = (reqM * 1e6) * (ms / 1000) * memGb * 0.0000166667;
          const leTotal = leReq + leComp;
          const save = leTotal - cfTotal;
          const mult = cfTotal > 0 ? (leTotal / cfTotal).toFixed(1) : '1.0';

          document.getElementById('cfOut').innerHTML = `
            <div class="m-row good"><span>CloudFront Functions ($0.10/M flat · $0 duration)</span><strong>$${cfTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Lambda@Edge ($${leReq.toFixed(2)} reqs + $${leComp.toFixed(2)} compute)</span><strong>$${leTotal.toFixed(2)} /mo (${mult}x)</strong></div>
            <div class="m-row good"><span>Monthly Savings Using CloudFront Functions ($${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcEdge);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-batch-vs-prompt-caching-calculator",
        "short": "Bedrock Batch vs Prompt Caching",
        "title": "AWS Bedrock Batch Inference (50% Off) vs On-Demand Prompt Caching (90% Off) Break-Even Calculator (2026)",
        "desc": "Amazon Bedrock Batch Inference (50% off) and Prompt Caching (90% off cached input) are mutually exclusive. Find which option yields the lowest monthly LLM bill for your workload.",
        "badge": "AWS BEDROCK LLM FINOPS",
        "h1": "Bedrock Batch Inference (50% Off) vs Prompt Caching (90% Off) Calculator",
        "lead": "You cannot stack Bedrock Batch Inference (50% off) with Prompt Caching (up to 90% off cached input). Model your exact static prefix ratio, cache hit rate, and output tokens to pick the cheaper API.",
        "cta_text": "Want the production FastAPI + Bedrock Prompt Caching + Terraform Starter Kit?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Get AWS AI SaaS Terraform Starter (MIT) →",
        "faqs": [
            ("Can I use Prompt Caching with Amazon Bedrock Batch Inference?", "No. Prompt Caching checkpoints are only supported on real-time On-Demand endpoints (Converse/InvokeModel) and are incompatible with Bedrock Batch Inference JSONL jobs."),
            ("When does On-Demand Prompt Caching beat the 50% Batch Inference discount?", "When your prompts share a large static prefix (system prompt, RAG docs, or MCP tool schemas) with >60% prefix share and >40% cache hit rate, 90% off cached input reads often beats the flat 50% batch discount—while staying real-time."),
            ("When is Bedrock Batch Inference (50% off) the clear winner?", "For asynchronous pipelines (nightly summarization, bulk extraction, evals) where every prompt is unique or output tokens dominate the cost, Batch Inference cuts both input AND output tokens by 50%.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="bpInM">Monthly Input Tokens (Millions)</label>
            <input id="bpInM" type="number" class="input" value="200" min="1" oninput="calcBP()">
            <label class="lbl" for="bpOutM">Monthly Output Tokens (Millions)</label>
            <input id="bpOutM" type="number" class="input" value="20" min="1" oninput="calcBP()">
            <label class="lbl" for="bpPrefixPct">Repeatable Static Prefix / Schema Share of Input (%)</label>
            <input id="bpPrefixPct" type="number" class="input" value="75" min="0" max="95" oninput="calcBP()">
            <label class="lbl" for="bpHitPct">Prompt Cache Read Hit Rate on Static Prefix (%)</label>
            <input id="bpHitPct" type="number" class="input" value="85" min="0" max="98" oninput="calcBP()">
            <label class="lbl" for="bpModel">Amazon Bedrock Model Tier (In / Out per 1M)</label>
            <select id="bpModel" class="input" onchange="calcBP()">
              <option value="3.0,15.0" selected>Claude Sonnet 4 ($3.00 in / $15.00 out)</option>
              <option value="0.8,4.0">Claude Haiku 4 ($0.80 in / $4.00 out)</option>
              <option value="0.8,3.2">Amazon Nova Pro ($0.80 in / $3.20 out)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Amazon Bedrock Cost Comparison</div>
            <div id="bpOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcBP(){
          const inM = Math.max(1, Number(document.getElementById('bpInM').value)||1);
          const outM = Math.max(1, Number(document.getElementById('bpOutM').value)||1);
          const pref = Math.min(95, Math.max(0, Number(document.getElementById('bpPrefixPct').value)||0)) / 100;
          const hit = Math.min(98, Math.max(0, Number(document.getElementById('bpHitPct').value)||0)) / 100;
          const [inP, outP] = document.getElementById('bpModel').value.split(',').map(Number);

          const stdCost = inM * inP + outM * outP;
          const batchCost = stdCost * 0.50;
          const prefixM = inM * pref;
          const dynamicM = inM - prefixM;
          const cacheReadM = prefixM * hit;
          const cacheWriteM = prefixM * (1 - hit);
          const cacheCost = (dynamicM * inP) + (cacheReadM * inP * 0.10) + (cacheWriteM * inP * 1.25) + (outM * outP);

          const winner = cacheCost <= batchCost ? 'On-Demand Prompt Caching (Real-Time + Cheaper)' : 'Bedrock Batch Inference (50% Off Async)';
          const save = Math.abs(batchCost - cacheCost);

          document.getElementById('bpOut').innerHTML = `
            <div class="m-row"><span>Standard On-Demand (No Cache / No Batch)</span><strong>$${stdCost.toFixed(2)} /mo</strong></div>
            <div class="m-row ${batchCost < cacheCost ? 'good' : ''}"><span>Bedrock Batch Inference (Flat 50% Off In+Out, Async 24h)</span><strong>$${batchCost.toFixed(2)} /mo</strong></div>
            <div class="m-row ${cacheCost <= batchCost ? 'good' : ''}"><span>On-Demand + Prompt Caching (0.1x Read / 1.25x Write, Real-Time)</span><strong>$${cacheCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Lowest Cost Strategy</span><strong>${winner} (saves $${save.toFixed(2)}/mo)</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcBP);
        </script>
        """
    },
    {
        "slug": "aws-rds-proxy-vs-pgbouncer-cost-calculator",
        "short": "RDS Proxy vs PgBouncer",
        "title": "AWS RDS Proxy ($0.015/vCPU-hr) vs PgBouncer on EC2/Fargate Cost Calculator (2026)",
        "desc": "Compare monthly database connection pooling costs between AWS RDS Proxy (billed per underlying DB vCPU, min 2 vCPUs) and self-hosted PgBouncer on EC2 Graviton or ECS Fargate.",
        "badge": "AWS DATABASE FINOPS",
        "h1": "AWS RDS Proxy vs PgBouncer (EC2/Fargate) Cost Calculator",
        "lead": "AWS RDS Proxy scales vertically with your database vCPUs ($0.015/vCPU-hr, min 2 vCPUs = $21.90/mo; 16 vCPUs = $175.20/mo), whereas PgBouncer on EC2/Fargate stays flat at $6–$18/mo regardless of DB size.",
        "cta_text": "Want automated RDS, EBS & AWS FinOps waste checks in your CLI or IDE?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How is AWS RDS Proxy priced?", "For provisioned RDS databases in us-east-1, RDS Proxy charges ~$0.015 per vCPU-hour of the underlying database instance (minimum 2 vCPUs = ~$21.90/mo), regardless of traffic volume."),
            ("Why does PgBouncer save more money on larger RDS instances?", "PgBouncer's compute cost depends on connection throughput rather than database vCPUs—a redundant pair of t4g.small EC2 instances (~$12.26/mo) or ECS Fargate tasks (~$18/mo) can front a 16-vCPU or 32-vCPU database where RDS Proxy costs $175–$350/mo."),
            ("When is AWS RDS Proxy worth the extra cost?", "When you run bursty AWS Lambda functions that trigger connection storms, need native IAM database authentication + Secrets Manager rotation, and want zero failover/patching ops.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="rpVcpu">Underlying RDS / Aurora Database Total vCPUs (Min 2)</label>
            <input id="rpVcpu" type="number" class="input" value="8" min="2" oninput="calcRP()">
            <label class="lbl" for="rpAz">RDS Proxy Deployment (Single-AZ / Multi-AZ Read+Write)</label>
            <select id="rpAz" class="input" onchange="calcRP()">
              <option value="1" selected>1× Writer Instance (Standard)</option>
              <option value="2">2× Instances (Writer + Read Replica)</option>
            </select>
            <label class="lbl" for="rpPgMode">Self-Hosted PgBouncer Architecture</label>
            <select id="rpPgMode" class="input" onchange="calcRP()">
              <option value="12.26" selected>2× EC2 t4g.small HA (~$12.26/mo)</option>
              <option value="18.00">2× ECS Fargate 0.25 vCPU HA (~$18.00/mo)</option>
              <option value="0">ECS App Sidecar (Spare Task Capacity = $0)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Connection Pooling Cost (us-east-1)</div>
            <div id="rpOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcRP(){
          const vcpu = Math.max(2, Number(document.getElementById('rpVcpu').value)||2);
          const mult = Number(document.getElementById('rpAz').value);
          const pgCost = Number(document.getElementById('rpPgMode').value);

          const rdsProxy = vcpu * mult * 0.015 * 730;
          const save = Math.max(0, rdsProxy - pgCost);

          document.getElementById('rpOut').innerHTML = `
            <div class="m-row"><span>AWS RDS Proxy (${vcpu * mult} total DB vCPUs @ $0.015/vCPU-hr)</span><strong>$${rdsProxy.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Self-Hosted PgBouncer (Flat Infra Cost)</span><strong>$${pgCost.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings with PgBouncer ($${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcRP);
        </script>
        """
    },
    {
        "slug": "aws-bedrock-guardrails-cost-calculator",
        "short": "Bedrock Guardrails Cost",
        "title": "Amazon Bedrock Guardrails Cost Calculator — Text Units, PII, Grounding & Automated Reasoning (2026)",
        "desc": "Calculate monthly Amazon Bedrock Guardrails spend per 1,000 text units (1,000 chars each) across Content Filters ($0.15), Denied Topics ($0.15), PII ($0.10), Contextual Grounding ($0.10) & Automated Reasoning ($0.17).",
        "badge": "AWS BEDROCK AI SAFETY FINOPS",
        "h1": "Amazon Bedrock Guardrails Cost Calculator",
        "lead": "Bedrock Guardrails bills per 1,000 text units (up to 1,000 characters each) on BOTH input prompts and model outputs, stacked additively across each enabled safeguard.",
        "cta_text": "Want production FastAPI + Bedrock Converse + Guardrails + Terraform?",
        "cta_link": "https://github.com/gabhack/aws-ai-saas-terraform-starter",
        "cta_btn": "Get AWS AI SaaS Terraform Starter (MIT) →",
        "faqs": [
            ("How is an Amazon Bedrock Guardrails text unit counted?", "1 text unit equals up to 1,000 characters (rounded up), evaluated separately on the user input prompt and the model output response."),
            ("Which Amazon Bedrock Guardrails filters are free?", "Custom Word Filters (blocklists) and Custom Regex Sensitive Information filters are free ($0.00); managed Content Filters ($0.15/1k), Denied Topics ($0.15/1k), PII ($0.10/1k), Contextual Grounding ($0.10/1k), and Automated Reasoning ($0.17/1k) are additive."),
            ("Why can Guardrails cost more than lightweight LLM tokens?", "On cheap models like Claude Haiku or Amazon Nova Micro, stacking 4 paid Guardrails ($0.50+/1k text units) on long RAG prompts can exceed the underlying LLM token cost unless you filter only user turns or use free regex/word filters.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="bgReqs">Monthly LLM Interactions Evaluated</label>
            <input id="bgReqs" type="number" class="input" value="100000" min="1000" oninput="calcGR()">
            <label class="lbl" for="bgInCh">Avg Input Prompt Length (Characters)</label>
            <input id="bgInCh" type="number" class="input" value="2500" min="100" oninput="calcGR()">
            <label class="lbl" for="bgOutCh">Avg Model Output Length (Characters)</label>
            <input id="bgOutCh" type="number" class="input" value="1500" min="100" oninput="calcGR()">
            <label class="lbl">Enabled Paid Safeguards (per 1,000 Text Units)</label>
            <div style="display:flex; flex-direction:column; gap:0.35rem; font-size:0.86rem;">
              <label><input id="grContent" type="checkbox" checked onchange="calcGR()"> Content Filters ($0.15 / 1k)</label>
              <label><input id="grTopics" type="checkbox" checked onchange="calcGR()"> Denied Topics ($0.15 / 1k)</label>
              <label><input id="grPii" type="checkbox" checked onchange="calcGR()"> PII Redaction ($0.10 / 1k)</label>
              <label><input id="grGround" type="checkbox" onchange="calcGR()"> Contextual Grounding / Hallucination ($0.10 / 1k)</label>
              <label><input id="grReason" type="checkbox" onchange="calcGR()"> Automated Reasoning Policy ($0.17 / 1k)</label>
            </div>
          </div>
          <div class="card">
            <div class="lbl">Monthly Bedrock Guardrails Spend</div>
            <div id="grOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcGR(){
          const reqs = Math.max(100, Number(document.getElementById('bgReqs').value)||1000);
          const inUnits = Math.ceil(Math.max(1, Number(document.getElementById('bgInCh').value)||1000) / 1000);
          const outUnits = Math.ceil(Math.max(1, Number(document.getElementById('bgOutCh').value)||1000) / 1000);
          const rate = (document.getElementById('grContent').checked ? 0.15 : 0)
            + (document.getElementById('grTopics').checked ? 0.15 : 0)
            + (document.getElementById('grPii').checked ? 0.10 : 0)
            + (document.getElementById('grGround').checked ? 0.10 : 0)
            + (document.getElementById('grReason').checked ? 0.17 : 0);

          const totalUnitsPerReq = inUnits + outUnits;
          const totalUnitsK = (reqs * totalUnitsPerReq) / 1000;
          const monthlyCost = totalUnitsK * rate;
          const perReq = monthlyCost / reqs;

          document.getElementById('grOut').innerHTML = `
            <div class="m-row"><span>Text Units per Request (${inUnits} in + ${outUnits} out)</span><strong>${totalUnitsPerReq} units</strong></div>
            <div class="m-row"><span>Combined Safeguard Rate (Additive)</span><strong>$${rate.toFixed(2)} / 1k units</strong></div>
            <div class="m-row good"><span>Estimated Monthly Guardrails Cost ($${(monthlyCost*12).toFixed(0)}/yr)</span><strong>$${monthlyCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Cost Added per User Interaction</span><strong>$${perReq.toFixed(5)} /req</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcGR);
        </script>
        """
    },
    {
        "slug": "aws-amp-prometheus-vs-cloudwatch-metrics-calculator",
        "short": "AMP Prometheus vs CloudWatch",
        "title": "Amazon Managed Prometheus (AMP) vs CloudWatch Custom Metrics Cost Calculator (2026)",
        "desc": "Calculate up to 95%+ observability savings moving high-cardinality Kubernetes/OpenTelemetry metrics from CloudWatch ($0.30/metric) to Amazon Managed Service for Prometheus (AMP per-sample billing).",
        "badge": "AWS OBSERVABILITY FINOPS",
        "h1": "Amazon Managed Prometheus (AMP) vs CloudWatch Custom Metrics Calculator",
        "lead": "CloudWatch charges $0.30/month for every unique metric+dimension combo (10,000 K8s series = $3,000/mo), while AMP bills per ingested sample ($0.90 per 10M samples — often 50x–70x cheaper).",
        "cta_text": "Want automated AWS observability & FinOps waste detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Why is Amazon Managed Prometheus (AMP) so much cheaper than CloudWatch for Kubernetes?", "CloudWatch bills per unique time-series cardinality ($0.30/metric/mo for the first 10k), punishing dynamic pod/container labels. AMP bills per ingested sample ($0.90 per 10M samples up to 2B), making 10,000 series scraped every 60s cost ~$41/mo instead of $3,000/mo."),
            ("When is CloudWatch Custom Metrics cheaper than AMP?", "For low-cardinality workloads (<100–200 fixed custom metrics on monoliths or Lambda), CloudWatch costs $30–$60/mo with zero Prometheus scraper or Grafana setup."),
            ("How are AMP queries and storage billed?", "AMP charges ~$0.03/GB-month for metric storage and $0.10 per 1 billion Query Samples Processed (QSP) via PromQL.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ampSeries">Unique Active Time-Series (Metric × Label Combos)</label>
            <input id="ampSeries" type="number" class="input" value="10000" min="10" oninput="calcAMP()">
            <label class="lbl" for="ampInterval">Scrape / Push Interval (Seconds)</label>
            <select id="ampInterval" class="input" onchange="calcAMP()">
              <option value="15">15 seconds (High-Frequency K8s)</option>
              <option value="30">30 seconds</option>
              <option value="60" selected>60 seconds (Standard 1-min)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Metrics Observability Cost (us-east-1)</div>
            <div id="ampOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcAMP(){
          const series = Math.max(10, Number(document.getElementById('ampSeries').value)||1000);
          const interval = Number(document.getElementById('ampInterval').value) || 60;
          const samplesPerMonth = series * (2592000 / interval);
          const samples10M = samplesPerMonth / 1e7;
          const ampIngest = samples10M <= 200 ? samples10M * 0.90 : (200 * 0.90 + (samples10M - 200) * 0.35);
          const ampStorage = (samplesPerMonth * 2 / 1e9) * 0.03;
          const ampTotal = ampIngest + ampStorage + 1.5;

          const cwTier1 = Math.min(series, 10000) * 0.30;
          const cwTier2 = Math.max(0, series - 10000) * 0.10;
          const cwTotal = cwTier1 + cwTier2;
          const save = cwTotal - ampTotal;

          document.getElementById('ampOut').innerHTML = `
            <div class="m-row good"><span>Amazon Managed Prometheus (AMP · ${(samplesPerMonth/1e6).toFixed(0)}M samples)</span><strong>$${ampTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>CloudWatch Custom Metrics (${series.toLocaleString()} unique series)</span><strong>$${cwTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Monthly Savings Using AMP ($${(Math.max(0,save)*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcAMP);
        </script>
        """
    },
    {
        "slug": "aws-dynamodb-streams-vs-kinesis-cdc-calculator",
        "short": "DynamoDB Streams vs Kinesis CDC",
        "title": "AWS DynamoDB Streams vs Kinesis Data Streams CDC Cost Calculator (2026)",
        "desc": "Compare monthly DynamoDB Change Data Capture (CDC) costs between native DynamoDB Streams ($0 with Lambda triggers, 24h retention) and Kinesis Data Streams (shards, CDC units & 365-day replay).",
        "badge": "AWS STREAMING FINOPS",
        "h1": "DynamoDB Streams vs Kinesis Data Streams CDC Calculator",
        "lead": "Native DynamoDB Streams is $0/mo when consumed by AWS Lambda (24h retention), whereas Kinesis Data Streams adds shard-hours ($10.80/shard/mo) and CDC units in exchange for 365-day replay and multi-consumer fan-out.",
        "cta_text": "Want automated AWS streaming & database FinOps checks in your CLI?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Is DynamoDB Streams free when triggered by AWS Lambda?", "Yes. Turning on DynamoDB Streams costs $0, and GetRecords calls made by standard AWS Lambda event source mappings are completely free (non-Lambda consumers get 2.5M free reads/mo, then $0.02/100k)."),
            ("When should I pay for Kinesis Data Streams for DynamoDB instead?", "Choose Kinesis Data Streams when you need retention longer than 24 hours (up to 365 days for replay/audit), more than 2 concurrent consumers (Enhanced Fan-Out), or direct ingestion into Firehose/Glue/OpenSearch.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="cdcWritesM">Monthly DynamoDB Item Writes / Changes (Millions, ~1 KB avg)</label>
            <input id="cdcWritesM" type="number" class="input" value="25" min="1" oninput="calcCDC()">
            <label class="lbl" for="cdcShards">Kinesis Provisioned Shards ($0.015/shard-hr)</label>
            <input id="cdcShards" type="number" class="input" value="2" min="1" oninput="calcCDC()">
            <label class="lbl" for="cdcConsumer">DynamoDB Streams Consumer Type</label>
            <select id="cdcConsumer" class="input" onchange="calcCDC()">
              <option value="lambda" selected>AWS Lambda Trigger ($0 GetRecords)</option>
              <option value="custom">Custom App Poller ($0.02 / 100k after 2.5M free)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly DynamoDB CDC Cost Breakdown (us-east-1)</div>
            <div id="cdcOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcCDC(){
          const wM = Math.max(1, Number(document.getElementById('cdcWritesM').value)||1);
          const shards = Math.max(1, Number(document.getElementById('cdcShards').value)||1);
          const isLambda = document.getElementById('cdcConsumer').value === 'lambda';

          const ddbStream = isLambda ? 0 : Math.max(0, (wM - 2.5)) * 0.20;
          const kinesisShards = shards * 0.015 * 730;
          const kinesisCdc = wM * 0.65; // CDC units + PUT payload overhead
          const kinesisTotal = kinesisShards + kinesisCdc;

          document.getElementById('cdcOut').innerHTML = `
            <div class="m-row good"><span>DynamoDB Streams (${isLambda ? 'Lambda Trigger = Free' : 'Custom Poller'})</span><strong>$${ddbStream.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Kinesis Data Streams (${shards} shards $${kinesisShards.toFixed(2)} + CDC $${kinesisCdc.toFixed(2)})</span><strong>$${kinesisTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings with DynamoDB Streams (if 24h retention fits)</span><strong>$${Math.max(0, kinesisTotal - ddbStream).toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcCDC);
        </script>
        """
    },
    {
        "slug": "aws-global-accelerator-vs-cloudfront-calculator",
        "short": "Global Accelerator vs CloudFront",
        "title": "AWS Global Accelerator vs Amazon CloudFront Cost & Latency Calculator (2026)",
        "desc": "Compare monthly edge delivery costs between Amazon CloudFront (L7 HTTP caching, $0 base fee) and AWS Global Accelerator (L4 TCP/UDP Anycast, $18/mo base + DT-Premium).",
        "badge": "AWS GLOBAL NETWORKING",
        "h1": "AWS Global Accelerator vs Amazon CloudFront Cost Calculator",
        "lead": "CloudFront ($0 fixed fee) caches HTTP/HTTPS at the edge for maximum web speed & savings. Global Accelerator ($0.025/hr + DT-Premium) accelerates non-cacheable TCP/UDP traffic with 2 static Anycast IPs.",
        "cta_text": "Want automated AWS networking & egress cost checks in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("How much does AWS Global Accelerator cost per month?", "Global Accelerator charges a fixed $0.025/hr (~$18.25/mo per accelerator) PLUS a Data Transfer Premium (~$0.015+/GB) on top of standard AWS regional Data Transfer Out ($0.09/GB), with no free tier."),
            ("When should I choose CloudFront instead of Global Accelerator?", "Always choose CloudFront for HTTP/HTTPS websites, APIs, WebSockets, and media—you get $0 base fees, 1 TB/mo free tier, free origin-to-CloudFront transfer, and edge caching that slashes origin load.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="gaTb">Monthly Global Outbound Traffic (TB)</label>
            <input id="gaTb" type="number" class="input" value="10" min="1" oninput="calcGA()">
            <label class="lbl" for="gaReqsM">Monthly HTTP Requests (Millions — for CloudFront)</label>
            <input id="gaReqsM" type="number" class="input" value="50" min="1" oninput="calcGA()">
            <label class="lbl" for="gaAccel">Number of Global Accelerators ($18.25/mo each)</label>
            <input id="gaAccel" type="number" class="input" value="1" min="1" oninput="calcGA()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Edge Delivery Cost Comparison (US/EU)</div>
            <div id="gaOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcGA(){
          const tb = Math.max(1, Number(document.getElementById('gaTb').value)||1);
          const gb = tb * 1024;
          const reqM = Math.max(1, Number(document.getElementById('gaReqsM').value)||1);
          const acc = Math.max(1, Number(document.getElementById('gaAccel').value)||1);

          const cfCost = (gb * 0.085) + (reqM * 100 * 0.01);
          const gaFixed = acc * 0.025 * 730;
          const gaData = gb * (0.09 + 0.015);
          const gaTotal = gaFixed + gaData;
          const save = gaTotal - cfCost;

          document.getElementById('gaOut').innerHTML = `
            <div class="m-row good"><span>Amazon CloudFront (L7 HTTP Caching · $0 base)</span><strong>$${cfCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS Global Accelerator (L4 TCP/UDP · $${gaFixed.toFixed(0)} base + DT-Premium)</span><strong>$${gaTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Monthly Savings with CloudFront (for HTTP/HTTPS)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcGA);
        </script>
        """
    },
    {
        "slug": "aws-step-functions-distributed-map-vs-batch-calculator",
        "short": "Step Functions Map vs AWS Batch",
        "title": "AWS Step Functions Distributed Map ($0.025/1k) vs AWS Batch ($0 Orchestration + Spot) Cost Calculator (2026)",
        "desc": "Compare large-scale parallel processing costs between AWS Step Functions Distributed Map + Lambda and AWS Batch on EC2 Spot Instances (zero orchestration fee, up to 80% Spot savings).",
        "badge": "AWS PARALLEL COMPUTE FINOPS",
        "h1": "Step Functions Distributed Map vs AWS Batch Cost Calculator",
        "lead": "Step Functions Distributed Map excels at millions of fast serverless items ($0.025/1k transitions + Lambda), whereas AWS Batch charges $0 for orchestration and runs heavy jobs on EC2 Spot.",
        "cta_text": "Want automated AWS compute & FinOps waste detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Does AWS Batch charge an orchestration fee?", "No. AWS Batch itself is $0.00—you pay strictly for the underlying EC2 (On-Demand or Spot) or Fargate compute instances running your containers."),
            ("How is AWS Step Functions Distributed Map priced?", "Standard Workflows bill $0.025 per 1,000 state transitions, plus the separate compute cost of each AWS Lambda or ECS task invoked inside the Map loop."),
            ("When should I choose AWS Batch over Step Functions Distributed Map?", "For heavy, long-running container jobs (media rendering, ML inference, ETL >2 minutes per item), AWS Batch + EC2 Spot is typically 60%–85% cheaper than Standard Step Functions + Lambda/Fargate.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="sfItems">Monthly Parallel Items / Jobs Processed (Thousands)</label>
            <input id="sfItems" type="number" class="input" value="500" min="1" oninput="calcSFBatch()">
            <label class="lbl" for="sfStates">State Transitions per Item in Distributed Map</label>
            <input id="sfStates" type="number" class="input" value="4" min="1" oninput="calcSFBatch()">
            <label class="lbl" for="sfSec">Avg Compute Time per Item (Seconds @ 1 vCPU / 2 GB)</label>
            <input id="sfSec" type="number" class="input" value="15" min="1" oninput="calcSFBatch()">
          </div>
          <div class="card">
            <div class="lbl">Monthly Parallel Processing Cost (us-east-1)</div>
            <div id="sfBatchOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSFBatch(){
          const items = Math.max(1, Number(document.getElementById('sfItems').value)||1) * 1000;
          const states = Math.max(1, Number(document.getElementById('sfStates').value)||4);
          const sec = Math.max(1, Number(document.getElementById('sfSec').value)||15);

          const sfOrch = (items * states / 1000) * 0.025;
          const lambdaComp = items * sec * 2.0 * 0.0000133334 + (items / 1e6) * 0.20;
          const sfTotal = sfOrch + lambdaComp;

          const vcpuHrs = (items * sec) / 3600;
          const batchSpot = vcpuHrs * 0.015; // ~70% off c7g Spot per vCPU-hr
          const batchOnDemand = vcpuHrs * 0.045;
          const save = sfTotal - batchSpot;

          document.getElementById('sfBatchOut').innerHTML = `
            <div class="m-row"><span>Step Functions Distributed Map ($${sfOrch.toFixed(2)} orch + $${lambdaComp.toFixed(2)} Lambda)</span><strong>$${sfTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS Batch + EC2 On-Demand ($0 orchestration · ${vcpuHrs.toFixed(0)} vCPU-hrs)</span><strong>$${batchOnDemand.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>AWS Batch + EC2 Spot ($0 orchestration · ~70% off Spot)</span><strong>$${batchSpot.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Monthly Savings with AWS Batch Spot</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSFBatch);
        </script>
        """
    },
    {
        "slug": "aws-opensearch-serverless-vs-managed-ec2-calculator",
        "short": "OpenSearch Serverless vs EC2",
        "title": "AWS OpenSearch Serverless (OCU Floor $350–$700/mo) vs Managed OpenSearch EC2 Cost Calculator (2026)",
        "desc": "Compare AWS OpenSearch Serverless mandatory OCU floors (2–4 OCUs @ $0.24/hr = $350–$700/mo even idle) against Managed OpenSearch EC2 clusters starting at ~$28/mo.",
        "badge": "AWS SEARCH & VECTOR FINOPS",
        "h1": "AWS OpenSearch Serverless vs Managed EC2 Cost Calculator",
        "lead": "Amazon Bedrock Knowledge Bases defaults to OpenSearch Serverless—which enforces a 2–4 OCU floor ($350–$700/mo even at zero queries). Compare against right-sized Managed OpenSearch EC2 clusters.",
        "cta_text": "Want automated detection of expensive idle OpenSearch & AWS resources?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Why is AWS OpenSearch Serverless so expensive for small RAG or dev apps?", "OpenSearch Serverless bills at ~$0.24 per OCU-hour with a mandatory minimum floor of 2 OCUs (dev/test ~$350/mo) or 4 OCUs (production HA ~$700/mo), even with zero queries."),
            ("How much does a minimal Managed OpenSearch EC2 cluster cost?", "A single t3.small.search node with 10 GB gp3 EBS costs ~$28/month, and a 2-node Multi-AZ c6g.large.search production cluster runs ~$180–$220/month—often 3x cheaper than the 4-OCU Serverless floor."),
            ("What is an even cheaper AWS alternative for low-volume Bedrock RAG vectors?", "Amazon S3 Vectors or Aurora PostgreSQL with pgvector (scale-to-zero) eliminate the $350–$700/mo OpenSearch Serverless OCU floor.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="osOcus">OpenSearch Serverless Total OCUs (Min 2 Dev / 4 Prod HA @ $0.24/hr)</label>
            <input id="osOcus" type="number" class="input" value="4" min="2" oninput="calcOS()">
            <label class="lbl" for="osGb">Indexed Data / Vector Storage (GB)</label>
            <input id="osGb" type="number" class="input" value="50" min="1" oninput="calcOS()">
            <label class="lbl" for="osNode">Managed OpenSearch EC2 Cluster Equivalent</label>
            <select id="osNode" class="input" onchange="calcOS()">
              <option value="26.28">1× t3.small.search (Dev/PoC ~$26.28/mo)</option>
              <option value="182.50" selected>2× c6g.large.search Multi-AZ (~$182.50/mo)</option>
              <option value="365.00">2× r6g.large.search Memory-Opt (~$365.00/mo)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly OpenSearch Cost Breakdown (us-east-1)</div>
            <div id="osOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcOS(){
          const ocus = Math.max(2, Number(document.getElementById('osOcus').value)||4);
          const gb = Math.max(1, Number(document.getElementById('osGb').value)||50);
          const ec2Compute = Number(document.getElementById('osNode').value);

          const slTotal = (ocus * 0.24 * 730) + (gb * 0.024);
          const ec2Total = ec2Compute + (gb * 0.122);
          const save = slTotal - ec2Total;

          document.getElementById('osOut').innerHTML = `
            <div class="m-row"><span>OpenSearch Serverless (${ocus} OCUs @ $0.24/hr + ${gb}GB S3)</span><strong>$${slTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Managed OpenSearch EC2 (+ ${gb}GB EBS gp3)</span><strong>$${ec2Total.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Monthly Savings with Managed EC2 ($${(Math.max(0,save)*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcOS);
        </script>
        """
    },
    {
        "slug": "aws-network-firewall-vs-nat-gateway-calculator",
        "short": "Network Firewall + NAT Waiver",
        "title": "AWS Network Firewall ($0.395/hr) + NAT Gateway Fee Waiver Cost Calculator (2026)",
        "desc": "Calculate monthly AWS Network Firewall spend ($0.395/hr per AZ + $0.065/GB) including the official automatic AWS NAT Gateway hourly & per-GB fee waiver when service-chained.",
        "badge": "AWS NETWORK SECURITY FINOPS",
        "h1": "AWS Network Firewall + NAT Gateway Waiver Cost Calculator",
        "lead": "AWS Network Firewall costs $0.395/hr per AZ (~$288/mo) plus $0.065/GB inspected—but AWS automatically waives the hourly ($32.85/mo) and $0.045/GB fees of any NAT Gateway chained directly behind it.",
        "cta_text": "Want automated AWS networking & NAT Gateway waste audits locally?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Does AWS waive NAT Gateway fees behind AWS Network Firewall?", "Yes. AWS automatically waives both the $0.045/hr hourly fee and the $0.045/GB data processing fee for NAT Gateways service-chained directly behind an active AWS Network Firewall endpoint."),
            ("How much does a Multi-AZ AWS Network Firewall deployment cost?", "Across 2 AZs, primary Network Firewall endpoints cost ~$576.70/month before data inspection ($0.065/GB); across 3 AZs, ~$865/month."),
            ("How do I avoid paying $0.065/GB on S3 and DynamoDB traffic?", "Attach free VPC Gateway Endpoints for S3 and DynamoDB so internal AWS traffic bypasses both NAT Gateways and Network Firewall inspection completely.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="nfwAz">Availability Zones (Multi-AZ Endpoints)</label>
            <input id="nfwAz" type="number" class="input" value="2" min="1" max="6" oninput="calcNFW()">
            <label class="lbl" for="nfwGb">Monthly Inspected Egress Traffic (GB)</label>
            <input id="nfwGb" type="number" class="input" value="2000" min="1" oninput="calcNFW()">
            <label class="lbl" for="nfwAtp">Enable Advanced Threat Protection (+$0.005/GB)?</label>
            <select id="nfwAtp" class="input" onchange="calcNFW()">
              <option value="no" selected>Standard Inspection ($0.065/GB)</option>
              <option value="yes">With Advanced Threat Protection ($0.070/GB)</option>
            </select>
          </div>
          <div class="card">
            <div class="lbl">Monthly Firewall &amp; NAT Gateway Breakdown (us-east-1)</div>
            <div id="nfwOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcNFW(){
          const az = Math.max(1, Number(document.getElementById('nfwAz').value)||2);
          const gb = Math.max(1, Number(document.getElementById('nfwGb').value)||2000);
          const atp = document.getElementById('nfwAtp').value === 'yes';

          const natOnly = (az * 0.045 * 730) + (gb * 0.045);
          const fwRate = atp ? 0.070 : 0.065;
          const fwTotal = (az * 0.395 * 730) + (gb * fwRate);
          const netIncrement = fwTotal - natOnly;

          document.getElementById('nfwOut').innerHTML = `
            <div class="m-row"><span>Standalone NAT Gateways (${az} AZs · ${gb} GB @ $0.045/GB)</span><strong>$${natOnly.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Network Firewall + Chained NAT (NAT Fees Waived = $0)</span><strong>$${fwTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Automatic AWS NAT Gateway Fee Waiver Saved</span><strong>-$${natOnly.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Net Incremental Security Cost Above NAT Gateway</span><strong>+$${netIncrement.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcNFW);
        </script>
        """
    },
    {
        "slug": "aws-lambda-snapstart-python-dotnet-cost-calculator",
        "short": "Lambda SnapStart Python/.NET",
        "title": "AWS Lambda SnapStart Cost Calculator — Java ($0) vs Python/.NET Snapshot Cache & Restore Fees (2026)",
        "desc": "Calculate hidden AWS Lambda SnapStart snapshot caching ($0.0000015046/GB-sec per active version) and restore ($0.0001398/GB) fees for Python 3.12+ and .NET 8+ vs Java ($0).",
        "badge": "AWS SERVERLESS BILL-SHOCK",
        "h1": "AWS Lambda SnapStart Cost Calculator (Java vs Python/.NET)",
        "lead": "Lambda SnapStart is FREE for Java, but Python 3.12+ and .NET 8+ charge continuously for every active published version's snapshot cache. Uncleaned CI/CD versions cause silent monthly bill shock.",
        "cta_text": "Want automated serverless & AWS waste detection in your CI/CD or IDE?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Is AWS Lambda SnapStart free for Python and .NET?", "No. While Java SnapStart has $0 feature surcharge, Python 3.12+ and .NET 8+ bill ~$0.0000015046 per GB-second for snapshot caching (3-hour minimum per version) plus ~$0.0001398 per GB restored on cold starts."),
            ("Why do old CI/CD deployments cause Lambda SnapStart bill shock?", "Each published Lambda version creates its own cached memory snapshot billed 24/7. Leaving 25 old versions of a 1 GB Python function costs ~$97/month even at zero traffic."),
            ("How do I prevent SnapStart cache bloat?", "Add a post-deploy CI/CD cleanup step that deletes old published versions beyond your last 2 rollback versions.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="ssMem">Function Memory Size (MB)</label>
            <select id="ssMem" class="input" onchange="calcSS()">
              <option value="512">512 MB (0.5 GB)</option>
              <option value="1024" selected>1,024 MB (1 GB)</option>
              <option value="2048">2,048 MB (2 GB)</option>
            </select>
            <label class="lbl" for="ssVer">Active Published Versions Retained (e.g. CI/CD deploys)</label>
            <input id="ssVer" type="number" class="input" value="10" min="1" oninput="calcSS()">
            <label class="lbl" for="ssCold">Monthly Cold-Start Restores</label>
            <input id="ssCold" type="number" class="input" value="10000" min="0" oninput="calcSS()">
          </div>
          <div class="card">
            <div class="lbl">Monthly AWS Lambda SnapStart Surcharge (us-east-1)</div>
            <div id="ssOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcSS(){
          const memGb = Number(document.getElementById('ssMem').value) / 1024;
          const vers = Math.max(1, Number(document.getElementById('ssVer').value)||1);
          const cold = Math.max(0, Number(document.getElementById('ssCold').value)||0);

          const secMo = 30 * 24 * 3600;
          const cacheCost = vers * memGb * secMo * 0.0000015046;
          const restoreCost = cold * memGb * 0.0001397998;
          const pyTotal = cacheCost + restoreCost;
          const cleanTotal = (2 * memGb * secMo * 0.0000015046) + restoreCost;
          const save = Math.max(0, pyTotal - cleanTotal);

          document.getElementById('ssOut').innerHTML = `
            <div class="m-row good"><span>Java Managed Runtime SnapStart Surcharge</span><strong>$0.00 /mo (Free)</strong></div>
            <div class="m-row"><span>Python / .NET Snapshot Cache (${vers} versions × ${memGb} GB)</span><strong>$${cacheCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Python / .NET Snapshot Restores (${cold.toLocaleString()} cold starts)</span><strong>$${restoreCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Total Python / .NET SnapStart Add-On Cost</span><strong>$${pyTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Savings Pruning to 2 Active Versions ($${(save*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcSS);
        </script>
        """
    },
    {
        "slug": "aws-s3-intelligent-tiering-128kb-breakeven-calculator",
        "short": "S3 Intelligent-Tiering 128KB Calc",
        "title": "Amazon S3 Intelligent-Tiering 128 KB & 238 KB Break-Even Calculator (Monitoring Fee vs Savings 2026)",
        "desc": "Calculate whether Amazon S3 Intelligent-Tiering ($0.0025/1,000 objects monitoring fee) saves money or increases your bill based on average object size (128 KB exemption & 238 KB IA break-even).",
        "badge": "AWS S3 STORAGE FINOPS",
        "h1": "S3 Intelligent-Tiering 128 KB & 238 KB Break-Even Calculator",
        "lead": "S3 Intelligent-Tiering exempts objects <128 KB from monitoring, but charges $0.0025 per 1,000 objects >=128 KB. Objects between 128 KB and 238 KB can actually cost MORE in monitoring than 30-day IA saves.",
        "cta_text": "Want automated S3 & AWS storage FinOps auditing in your CLI or MCP?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("What is the 128 KB rule in Amazon S3 Intelligent-Tiering?", "Objects smaller than 128 KB are never eligible for auto-tiering in S3 Intelligent-Tiering; they stay in the Frequent Access tier and incur $0 monitoring fee."),
            ("What is the break-even object size for S3 Intelligent-Tiering?", "At 30 days (Infrequent Access savings of $0.0105/GB), the $0.0025/1k monitoring fee breaks even at ~238 KB per object. At 90 days (Archive Instant Access savings of $0.019/GB), break-even drops to ~132 KB."),
            ("When is S3 Intelligent-Tiering an automatic win?", "Whenever your average object size exceeds 512 KB and access patterns are unpredictable or cool down after 30–90 days.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="itObjM">Total Objects in Bucket (Millions)</label>
            <input id="itObjM" type="number" class="input" value="50" min="0.1" step="0.5" oninput="calcIT()">
            <label class="lbl" for="itKb">Average Object Size (KB)</label>
            <input id="itKb" type="number" class="input" value="180" min="1" oninput="calcIT()">
            <label class="lbl" for="itIaPct">Share Reaching 30-Day IA Tier (%)</label>
            <input id="itIaPct" type="number" class="input" value="40" min="0" max="100" oninput="calcIT()">
            <label class="lbl" for="itArcPct">Share Reaching 90-Day Archive Instant Tier (%)</label>
            <input id="itArcPct" type="number" class="input" value="40" min="0" max="100" oninput="calcIT()">
          </div>
          <div class="card">
            <div class="lbl">Monthly S3 Standard vs Intelligent-Tiering Verdict</div>
            <div id="itOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcIT(){
          const objM = Math.max(0.1, Number(document.getElementById('itObjM').value)||1);
          const kb = Math.max(1, Number(document.getElementById('itKb').value)||180);
          let ia = Math.min(100, Math.max(0, Number(document.getElementById('itIaPct').value)||0));
          let arc = Math.min(100 - ia, Math.max(0, Number(document.getElementById('itArcPct').value)||0));
          const freq = 100 - ia - arc;

          const totalGb = (objM * 1e6 * kb) / (1024 * 1024);
          const stdCost = totalGb * 0.023;
          const monitored = kb >= 128;
          const monFee = monitored ? (objM * 1000) * 0.0025 : 0;
          const itStorage = monitored
            ? totalGb * ((freq/100)*0.023 + (ia/100)*0.0125 + (arc/100)*0.004)
            : stdCost;
          const itTotal = monFee + itStorage;
          const save = stdCost - itTotal;

          document.getElementById('itOut').innerHTML = `
            <div class="m-row"><span>Total Storage Volume (${objM}M objects × ${kb} KB)</span><strong>${totalGb.toFixed(1)} GB</strong></div>
            <div class="m-row"><span>100% S3 Standard ($0.023/GB)</span><strong>$${stdCost.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>Monitoring Fee (${monitored ? '$0.0025/1k objects' : 'EXEMPT <128 KB'})</span><strong>$${monFee.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save >= 0 ? 'good' : ''}"><span>S3 Intelligent-Tiering Total</span><strong>$${itTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row ${save > 0 ? 'good' : ''}"><span>Net Monthly Result (${save >= 0 ? 'Saves' : 'Costs Extra'})</span><strong>${save >= 0 ? '+$' + save.toFixed(2) + ' saved' : '-$' + Math.abs(save).toFixed(2) + ' loss'} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcIT);
        </script>
        """
    },
    {
        "slug": "aws-datasync-vs-transfer-family-sftp-calculator",
        "short": "DataSync vs Transfer Family SFTP",
        "title": "AWS DataSync ($0.0125/GB) vs AWS Transfer Family SFTP ($216/mo + $0.04/GB) Cost Calculator (2026)",
        "desc": "Compare monthly AWS file transfer costs between AWS DataSync (pay-per-GB with $0 idle cost) and AWS Transfer Family SFTP ($0.30/hr always-on endpoint = ~$216/mo + $0.04/GB).",
        "badge": "AWS DATA TRANSFER FINOPS",
        "h1": "AWS DataSync vs AWS Transfer Family SFTP Cost Calculator",
        "lead": "AWS Transfer Family charges $0.30/hr (~$216/mo) per always-on SFTP endpoint PLUS $0.04/GB even when idle, while AWS DataSync bills strictly $0.0125/GB moved with $0 idle cost.",
        "cta_text": "Want automated AWS data transfer, NAT & idle resource detection in your repos?",
        "cta_link": "https://github.com/gabhack/aws-finops-guard",
        "cta_btn": "Get AWS FinOps Guard CLI + MCP (Free) →",
        "faqs": [
            ("Why does AWS Transfer Family SFTP cost ~$216/month even with zero traffic?", "Transfer Family bills $0.30 per hour per protocol endpoint (720–730 hours/month = ~$216–$219/mo) for keeping the managed SFTP server online 24/7, plus $0.04 per GB uploaded or downloaded."),
            ("How much does AWS DataSync cost for bulk storage migrations?", "AWS DataSync Basic mode charges $0.0125 per GB transferred with $0 idle hourly fees, making a 10 TB migration cost $125 total in DataSync fees."),
            ("When should I use AWS Transfer Family instead of DataSync?", "Use Transfer Family only when external B2B partners or legacy apps require a public/VPC SFTP, FTPS, or AS2 endpoint. Use DataSync for internal on-prem-to-AWS or cross-AWS bulk syncs.")
        ],
        "body_html": """
        <div class="tool-grid">
          <div class="card">
            <label class="lbl" for="dsGb">Monthly Data Transferred (GB)</label>
            <input id="dsGb" type="number" class="input" value="2000" min="1" oninput="calcDS()">
            <label class="lbl" for="dsEndpoints">Transfer Family SFTP Protocol Endpoints (24/7 @ $0.30/hr)</label>
            <input id="dsEndpoints" type="number" class="input" value="1" min="1" oninput="calcDS()">
            <label class="lbl" for="dsUsers">SFTP Password Users in Secrets Manager ($0.40/mo each)</label>
            <input id="dsUsers" type="number" class="input" value="5" min="0" oninput="calcDS()">
          </div>
          <div class="card">
            <div class="lbl">Monthly File Transfer Cost Breakdown (us-east-1)</div>
            <div id="dsOut" class="metrics"></div>
          </div>
        </div>
        <script>
        function calcDS(){
          const gb = Math.max(1, Number(document.getElementById('dsGb').value)||1);
          const ep = Math.max(1, Number(document.getElementById('dsEndpoints').value)||1);
          const users = Math.max(0, Number(document.getElementById('dsUsers').value)||0);

          const dsTotal = gb * 0.0125;
          const tfEndpoint = ep * 0.30 * 730;
          const tfData = gb * 0.04;
          const tfSecrets = users * 0.40;
          const tfTotal = tfEndpoint + tfData + tfSecrets;
          const save = tfTotal - dsTotal;

          document.getElementById('dsOut').innerHTML = `
            <div class="m-row good"><span>AWS DataSync Basic ($0.0125/GB · $0 idle)</span><strong>$${dsTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row"><span>AWS Transfer Family SFTP ($${tfEndpoint.toFixed(0)} endpoint + $${tfData.toFixed(2)} data + $${tfSecrets.toFixed(2)} secrets)</span><strong>$${tfTotal.toFixed(2)} /mo</strong></div>
            <div class="m-row good"><span>Monthly Savings Using DataSync ($${(Math.max(0,save)*12).toFixed(0)}/yr)</span><strong>$${save.toFixed(2)} /mo</strong></div>
          `;
        }
        window.addEventListener('DOMContentLoaded', calcDS);
        </script>
        """
    }
]

CSS = """:root {
  --bg: #0b1120; --card: #111827; --border: #1f2937; --text: #f8fafc; --muted: #94a3b8;
  --brand: #38bdf8; --brand-dark: #0284c7; --good: #10b981; --warn: #f59e0b; --bad: #ef4444;
}
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, -apple-system, BlinkMacSystemFont, sans-serif; background: var(--bg); color: var(--text); line-height: 1.55; }
a { color: var(--brand); }
.topbar { border-bottom: 1px solid var(--border); background: rgba(11,17,32,.92); position: sticky; top: 0; z-index: 20; backdrop-filter: blur(8px); }
.topbar-inner, .container { max-width: 1080px; margin: 0 auto; padding: 0.9rem 1.25rem; }
.topbar-inner { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: 0.65rem; text-decoration: none; color: var(--text); font-weight: 800; }
.brand-mark { width: 32px; height: 32px; border-radius: 8px; background: linear-gradient(135deg,#0284c7,#7c3aed); display: grid; place-items: center; font-size: 0.85rem; }
.nav { display: flex; gap: 0.9rem; align-items: center; flex-wrap: wrap; font-size: 0.88rem; }
.nav a { text-decoration: none; color: var(--muted); }
.nav a:hover { color: var(--text); }
.hero { padding: 1.8rem 0 1.2rem; }
.badge { display: inline-block; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em; padding: 0.25rem 0.6rem; border-radius: 999px; background: rgba(56,189,248,.14); color: var(--brand); margin-bottom: 0.65rem; }
h1 { margin: 0 0 0.55rem; font-size: clamp(1.65rem, 3vw, 2.3rem); line-height: 1.2; }
.lead { color: var(--muted); max-width: 760px; margin: 0 0 1rem; }
.cards-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem; margin: 1.2rem 0 2rem; }
.tool-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.2rem; margin: 1rem 0 1.8rem; }
.card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 1.2rem; }
.card h2, .card h3 { margin: 0 0 0.45rem; font-size: 1.1rem; }
.card p { margin: 0 0 0.85rem; color: var(--muted); font-size: 0.92rem; }
.lbl { display: block; font-size: 0.82rem; font-weight: 600; color: var(--muted); margin: 0.65rem 0 0.3rem; }
.input, .code-area { width: 100%; background: #020617; color: var(--text); border: 1px solid #334155; border-radius: 8px; padding: 0.65rem; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85rem; }
.code-out { background: #020617; border: 1px solid #334155; border-radius: 8px; padding: 0.85rem; overflow-x: auto; font-size: 0.83rem; white-space: pre-wrap; }
.cron-inputs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.6rem; }
.btn-row { display: flex; gap: 0.55rem; flex-wrap: wrap; margin-top: 0.8rem; }
.btn { display: inline-block; padding: 0.58rem 0.95rem; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: var(--text); text-decoration: none; font-weight: 600; font-size: 0.88rem; cursor: pointer; }
.btn:hover { border-color: var(--brand); }
.btn-primary { background: linear-gradient(135deg, var(--brand-dark), #6d28d9); border: none; color: #fff; }
.score-pill { padding: 0.6rem 0.85rem; border-radius: 8px; font-size: 0.9rem; margin-bottom: 0.8rem; background: #1e293b; }
.score-pill.good { background: rgba(16,185,129,.16); color: #6ee7b7; }
.score-pill.warn { background: rgba(245,158,11,.16); color: #fcd34d; }
.score-pill.bad { background: rgba(239,68,68,.16); color: #fca5a5; }
.finding { padding: 0.6rem 0.75rem; border-radius: 8px; margin-bottom: 0.5rem; font-size: 0.86rem; border-left: 3px solid var(--brand); background: rgba(15,23,42,.8); }
.f-critical, .f-high { border-left-color: var(--bad); }
.f-medium { border-left-color: var(--warn); }
.f-good { border-left-color: var(--good); }
.metrics-box { display: flex; flex-direction: column; gap: 0.55rem; }
.m-row { display: flex; justify-content: space-between; align-items: center; padding: 0.6rem 0.8rem; border-radius: 8px; background: #0f172a; font-size: 0.92rem; }
.m-row.good { background: rgba(16,185,129,.13); color: #6ee7b7; }
.m-note { font-size: 0.8rem; color: var(--muted); margin-top: 0.35rem; }
.cta-box { background: linear-gradient(135deg, rgba(2,132,199,.18), rgba(109,40,217,.18)); border: 1px solid rgba(56,189,248,.35); border-radius: 12px; padding: 1.25rem; margin: 1.5rem 0; display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; }
.growth-strip { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem; margin: 1.6rem 0 0.4rem; }
.lead-card { background: linear-gradient(135deg, rgba(16,185,129,.14), rgba(2,132,199,.16)); border: 1px solid rgba(16,185,129,.48); border-radius: 12px; padding: 1.15rem 1.25rem; display: flex; flex-direction: column; justify-content: space-between; gap: 0.7rem; }
.lead-card .badge { background: rgba(16,185,129,.22); color: #6ee7b7; margin-bottom: 0.3rem; }
.lead-card h2, .b2b-card h2 { margin: 0 0 0.3rem; font-size: 1.05rem; line-height: 1.3; }
.lead-card p, .b2b-card p { margin: 0; color: #cbd5e1; font-size: 0.86rem; line-height: 1.48; }
.lead-form { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.25rem; }
.lead-form .input { flex: 1; min-width: 190px; font-family: inherit; padding: 0.55rem 0.75rem; font-size: 0.86rem; }
.btn-emerald { background: linear-gradient(135deg, #059669, #0284c7); border: none; color: #fff; font-weight: 700; }
.btn-emerald:hover { filter: brightness(1.08); }
.b2b-card { background: rgba(17,24,39,.92); border: 1px solid #334155; border-radius: 12px; padding: 1.15rem 1.25rem; display: flex; flex-direction: column; justify-content: space-between; gap: 0.7rem; }
.b2b-card .badge { background: rgba(139,92,246,.18); color: #c4b5fd; margin-bottom: 0.3rem; }
.faq { border-top: 1px solid var(--border); padding-top: 1.2rem; margin-top: 1.5rem; }
.faq-item { margin-bottom: 1rem; }
.faq-item h3 { margin: 0 0 0.25rem; font-size: 0.98rem; }
.faq-item p { margin: 0; color: var(--muted); font-size: 0.9rem; }
footer { border-top: 1px solid var(--border); margin-top: 2.2rem; padding: 1.4rem 0 2.5rem; color: var(--muted); font-size: 0.84rem; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.8rem; }
"""

GA4 = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-Y8NYSKT483"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-Y8NYSKT483');
  document.addEventListener('click', function(e){
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if(!a) return;
    var h = a.getAttribute('href') || '';
    if(h.includes('gumroad.com/subscribe') || h.includes('gumroad.com/follow')) gtag('event', 'click_email_subscribe', {link_url: h});
    else if(h.includes('gumroad.com')) gtag('event', 'click_gumroad_checkout', {link_url: h});
    else if(h.includes('turingagentes.com') || h.includes('mailto:gabriel@turingagentes.com')) gtag('event', 'click_b2b_team', {link_url: h});
    else if(h.includes('cloudcert-lab')) gtag('event', 'click_cloudcert_lab', {link_url: h});
    else if(h.includes('amazon.com')) gtag('event', 'click_kdp_book', {link_url: h});
  });
  document.addEventListener('submit', function(e){
    var f = e.target;
    if(f && f.dataset && f.dataset.gaSubscribe) gtag('event', 'click_email_subscribe', {link_url: f.action || 'gumroad_subscribe_form'});
  });
</script>"""

def page_shell(title, desc, canonical, schema_obj, content, depth=0):
    prefix = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{canonical}" />
  <link rel="stylesheet" href="{prefix}styles.css" />
  <script type="application/ld+json">{json.dumps(schema_obj)}</script>
  {GA4}
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="{prefix}">
        <span class="brand-mark">AC</span>
        <span>AWS Cloud &amp; AI DevTools</span>
      </a>
      <nav class="nav">
        <a href="{prefix}">All {len(TOOLS)} Tools</a>
        <a href="https://gabhack.github.io/cloudcert-lab/" target="_blank" rel="noopener">CloudCert Lab</a>
        <a href="https://gabhack.github.io/turingtec-agent-studio/" target="_blank" rel="noopener">AI Agent Studio</a>
        <a href="https://turingagentes.com/?utm_source=aws-cloud-tools&amp;utm_medium=nav" target="_blank" rel="noopener">Live AI Agents</a>
        <a class="btn btn-primary" href="https://gabbler407.gumroad.com/l/cloudcert-lab-pro?wanted=true&amp;utm_source=aws-cloud-tools&amp;utm_medium=nav" target="_blank" rel="noopener">Pro Vault 4,220 Qs ($19.99)</a>
      </nav>
    </div>
  </header>
  <main class="container">
    {content}
    <section class="growth-strip" aria-label="Free AWS FinOps Checklist and B2B Team Options">
      <div class="lead-card">
        <div>
          <span class="badge">FREE FINOPS CHECKLIST · NEW TOOLS ALERTS</span>
          <h2>Get Free AWS FinOps 40% Savings Checklist &amp; New Tools Alerts</h2>
          <p>Receive our 2026–2027 AWS cost-reduction playbook (EBS gp3, Graviton, NAT Gateway, Bedrock Prompt Caching) plus instant alerts when we release new free browser tools. $0 forever, unsubscribe anytime.</p>
        </div>
        <form class="lead-form" action="https://gabbler407.gumroad.com/subscribe" method="get" target="_blank" rel="noopener" data-ga-subscribe="1">
          <input type="hidden" name="utm_source" value="aws-cloud-tools" />
          <input type="hidden" name="utm_medium" value="lead-magnet" />
          <input type="hidden" name="utm_campaign" value="finops-40-checklist" />
          <input class="input" type="email" name="email" placeholder="architect@company.com" aria-label="Your work or personal email" />
          <button class="btn btn-emerald" type="submit">Get Free Checklist →</button>
        </form>
      </div>
      <div class="b2b-card">
        <div>
          <span class="badge">B2B TEAM &amp; FINOPS AUDIT</span>
          <h2>AWS FinOps Audit, AI Agents &amp; Team Kits (5–10+ Seats)</h2>
          <p>Cut 30–40% AWS waste, deploy self-hosted B2B AI agents for your company, or license our FinOps &amp; CloudCert Vault Kits for your engineering team.</p>
        </div>
        <div class="btn-row" style="margin-top:0;">
          <a class="btn btn-primary" href="https://turingagentes.com/?utm_source=aws-cloud-tools&amp;utm_medium=b2b-card&amp;utm_campaign=finops-audit" target="_blank" rel="noopener">TuringAgentes.com →</a>
          <a class="btn" href="https://gabbler407.gumroad.com/?utm_source=aws-cloud-tools&amp;utm_medium=b2b-card&amp;utm_campaign=gumroad-kits" target="_blank" rel="noopener">Gumroad Kits</a>
          <a class="btn" href="mailto:gabriel@turingagentes.com?subject=AWS%20FinOps%20Audit%20%2F%20Team%20License">Email B2B</a>
        </div>
      </div>
    </section>
    <footer>
      <div>© 2026 TuringTec · 100% Client-Side Browser Tools (Zero Cloud Credentials Uploaded) · Updated {TODAY}</div>
      <div>
        <a href="https://github.com/gabhack/aws-finops-guard" target="_blank" rel="noopener">AWS FinOps Guard</a> ·
        <a href="https://gabhack.github.io/cloudcert-lab/" target="_blank" rel="noopener">CloudCert Lab (16 Certs · 4,220 Qs)</a> ·
        <a href="https://www.amazon.com/dp/B0HTKF39YF" target="_blank" rel="noopener">MCP &amp; AI Agents Handbook ($2.99)</a> ·
        <a href="https://turingagentes.com/" target="_blank" rel="noopener">TuringAgentes.com</a>
      </div>
    </footer>
  </main>
</body>
</html>"""

def classify_tool(t):
    s = (t["slug"] + " " + t["badge"]).lower()
    if any(k in s for k in ("iam", "terraform", "secrets", "cognito", "cloudtrail", "guardduty", "security-hub", "inspector", "macie")):
        return "security"
    if any(k in s for k in ("bedrock", "llm", "rag", "mcp", "agent", "gpu", "step-functions", "eventbridge", "sqs", "cloudwatch")):
        return "ai"
    if any(k in s for k in ("vpc", "nat-gateway", "transit-gateway", "cloudfront", "api-gateway", "waf", "route53")):
        return "network"
    if any(k in s for k in ("eks", "fargate", "app-runner", "ec2", "lambda")):
        return "compute"
    return "data"

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    extra_css = """
.filter-bar { display: flex; flex-direction: column; gap: 0.75rem; margin: 0.5rem 0 1.4rem; padding: 1rem; background: var(--card); border: 1px solid var(--border); border-radius: 12px; }
.search-row { display: flex; gap: 0.75rem; align-items: center; flex-wrap: wrap; }
.search-row .input { flex: 1; min-width: 240px; font-family: inherit; font-size: 0.94rem; padding: 0.7rem 0.9rem; }
.pill-row { display: flex; gap: 0.45rem; flex-wrap: wrap; }
.pill { padding: 0.38rem 0.78rem; border-radius: 999px; border: 1px solid #334155; background: #0f172a; color: var(--muted); font-size: 0.8rem; font-weight: 600; cursor: pointer; }
.pill:hover { border-color: var(--brand); color: var(--text); }
.pill.active { background: linear-gradient(135deg, var(--brand-dark), #6d28d9); border-color: transparent; color: #fff; }
.filter-meta { font-size: 0.82rem; color: var(--muted); }
"""
    (ROOT / "styles.css").write_text(CSS + extra_css, encoding="utf-8")
    (ROOT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

    # Home page
    cards = []
    counts = {"compute": 0, "data": 0, "network": 0, "ai": 0, "security": 0}
    for t in TOOLS:
        cat = classify_tool(t)
        counts[cat] += 1
        search_blob = f"{t['h1']} {t['short']} {t['desc']} {t['badge']} {t['slug']}".lower().replace('"', "")
        cards.append(f"""
        <article class="card tool-card" data-cat="{cat}" data-search="{search_blob}">
          <span class="badge">{t['badge']}</span>
          <h2><a href="tools/{t['slug']}/" style="text-decoration:none; color:inherit;">{t['h1']}</a></h2>
          <p>{t['desc']}</p>
          <a class="btn btn-primary" href="tools/{t['slug']}/">Open Free Tool →</a>
        </article>""")

    home_content = f"""
    <section class="hero">
      <span class="badge">{len(TOOLS)} FREE BROWSER-ONLY AWS &amp; AI ARCHITECTURE UTILITIES · ZERO SIGNUP</span>
      <h1>AWS Cloud, FinOps &amp; LLM Developer Tools</h1>
      <p class="lead">Fast, privacy-first browser tools built by an AWS Cloud Architect: audit IAM least-privilege policies, estimate Amazon Bedrock &amp; RAG vector spend, compare EKS/Fargate/App Runner, RDS Extended Support, Valkey, Aurora DSQL, and lint Terraform for AWS waste.</p>
    </section>
    <section class="filter-bar" aria-label="Search and filter AWS developer tools">
      <div class="search-row">
        <input id="toolSearch" type="search" class="input" placeholder="Search {len(TOOLS)} AWS &amp; AI tools (e.g. Bedrock, EKS, RDS, Valkey, VPC, NAT, Cognito, Terraform)..." oninput="filterTools()" />
        <span id="toolCount" class="filter-meta">Showing {len(TOOLS)} of {len(TOOLS)} free tools</span>
      </div>
      <div class="pill-row" role="group" aria-label="Tool categories">
        <button class="pill active" data-cat="all" onclick="setCat('all')">All ({len(TOOLS)})</button>
        <button class="pill" data-cat="compute" onclick="setCat('compute')">Compute &amp; Containers ({counts['compute']})</button>
        <button class="pill" data-cat="data" onclick="setCat('data')">Databases &amp; Storage ({counts['data']})</button>
        <button class="pill" data-cat="network" onclick="setCat('network')">Networking &amp; Edge ({counts['network']})</button>
        <button class="pill" data-cat="ai" onclick="setCat('ai')">AI / Bedrock &amp; Serverless ({counts['ai']})</button>
        <button class="pill" data-cat="security" onclick="setCat('security')">Security, Auth &amp; IaC ({counts['security']})</button>
      </div>
    </section>
    <section id="toolsGrid" class="cards-grid">{''.join(cards)}</section>
    <script>
    let activeCat = 'all';
    function setCat(cat) {{
      activeCat = cat;
      document.querySelectorAll('.pill').forEach(b => b.classList.toggle('active', b.dataset.cat === cat));
      filterTools();
    }}
    function filterTools() {{
      const q = (document.getElementById('toolSearch').value || '').trim().toLowerCase();
      const cards = document.querySelectorAll('.tool-card');
      let shown = 0;
      cards.forEach(c => {{
        const matchCat = activeCat === 'all' || c.dataset.cat === activeCat;
        const matchQ = !q || c.dataset.search.includes(q);
        const ok = matchCat && matchQ;
        c.style.display = ok ? '' : 'none';
        if (ok) shown++;
      }});
      document.getElementById('toolCount').textContent = `Showing ${{shown}} of ${{cards.length}} free tools`;
      const params = new URLSearchParams();
      if (q) params.set('q', q);
      if (activeCat !== 'all') params.set('cat', activeCat);
      const qs = params.toString();
      history.replaceState(null, '', qs ? '?' + qs : window.location.pathname);
    }}
    window.addEventListener('DOMContentLoaded', () => {{
      const params = new URLSearchParams(window.location.search);
      if (params.get('q')) document.getElementById('toolSearch').value = params.get('q');
      if (params.get('cat')) setCat(params.get('cat'));
      else if (params.get('q')) filterTools();
    }});
    </script>
    <section class="cta-box">
      <div>
        <strong>Need automated AWS FinOps, AI Agents, or AWS/Azure/GCP/CompTIA Certification Prep?</strong>
        <div style="color:var(--muted); font-size:0.9rem; margin-top:0.2rem;">Explore our open-core CLI/MCP tools, 4,220-question 16-cert exam simulator, and self-hosted AI Agent kits.</div>
      </div>
      <div class="btn-row" style="margin-top:0;">
        <a class="btn btn-primary" href="https://gabbler407.gumroad.com/l/cloudcert-lab-pro?wanted=true&amp;utm_source=aws-cloud-tools&amp;utm_medium=home-cta" target="_blank" rel="noopener">Unlock 4,220 Qs Pro Vault ($19.99) →</a>
        <a class="btn" href="https://gabhack.github.io/cloudcert-lab/?utm_source=aws-cloud-tools&amp;utm_medium=home-cta" target="_blank" rel="noopener">Try 240 Free Exam Qs</a>
      </div>
    </section>"""

    home_schema = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "AWS Cloud & AI DevTools by TuringTec",
        "url": f"{BASE_URL}/",
        "description": f"{len(TOOLS)} free client-side AWS FinOps, AI/Bedrock, Networking, Database & IAM developer calculators with zero signup.",
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{BASE_URL}/?q={{search_term_string}}",
            "query-input": "required name=search_term_string"
        }
    }
    (ROOT / "index.html").write_text(
        page_shell("AWS Cloud, FinOps & LLM Developer Tools (Free Browser Suite 2026) | TuringTec",
                   home_schema["description"], f"{BASE_URL}/", home_schema, home_content, depth=0),
        encoding="utf-8"
    )

    # Individual tool pages
    sitemap_urls = [f"{BASE_URL}/"]
    llms_lines = [
        "# AWS Cloud, FinOps & LLM Developer Tools (Free Browser Suite)",
        "",
        "> 100% client-side, zero-credential AWS & AI developer utilities built by TuringTec: IAM Policy Auditor, Bedrock/LLM Token Cost Calculator, EventBridge 6-Field Cron Builder, ECS Fargate Graviton Calculator, DynamoDB On-Demand vs Provisioned Calculator, and Terraform FinOps Linter.",
        "",
        f"- Home Hub: {BASE_URL}/",
        "- Open-Core CLI + MCP: https://github.com/gabhack/aws-finops-guard",
        "- Gumroad CloudCert Pro Vault ($19.99 · 4,220 Qs · 16 Certs): https://gabbler407.gumroad.com/l/cloudcert-lab-pro",
        "- CloudCert Lab Simulator (16 Certs / 4,220 Qs): https://gabhack.github.io/cloudcert-lab/",
        "- Live B2B AI Employees: https://turingagentes.com/",
        "",
        "## Free Interactive Tools",
    ]

    for t in TOOLS:
        tdir = ROOT / "tools" / t["slug"]
        tdir.mkdir(parents=True, exist_ok=True)
        url = f"{BASE_URL}/tools/{t['slug']}/"
        sitemap_urls.append(url)
        llms_lines.append(f"- [{t['h1']}]({url}): {t['desc']}")

        faq_html = "".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in t["faqs"])
        other_links = " · ".join(
            f'<a href="../{o["slug"]}/">{o["short"]}</a>' for o in TOOLS if o["slug"] != t["slug"]
        )
        content = f"""
        <div style="font-size:0.84rem; color:var(--muted); margin-top:0.5rem;"><a href="../../">All {len(TOOLS)} Tools</a> / {t['short']}</div>
        <section class="hero" style="padding-top:0.8rem;">
          <span class="badge">{t['badge']}</span>
          <h1>{t['h1']}</h1>
          <p class="lead">{t['lead']}</p>
        </section>
        {t['body_html']}
        <section class="cta-box">
          <div>
            <strong>{t['cta_text']}</strong>
            <div style="color:var(--muted); font-size:0.88rem; margin-top:0.2rem;">Built by TuringTec · Zero SaaS lock-in · Instant access.</div>
          </div>
          <a class="btn btn-primary" href="{t['cta_link']}" target="_blank" rel="noopener">{t['cta_btn']}</a>
        </section>
        <section class="faq">
          <h2>Frequently Asked Questions</h2>
          {faq_html}
        </section>
        <div style="margin-top:1.2rem; font-size:0.86rem; color:var(--muted);">More free AWS &amp; AI tools: {other_links}</div>
        """
        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "WebApplication",
                    "name": t["h1"],
                    "url": url,
                    "applicationCategory": "DeveloperApplication",
                    "operatingSystem": "Any (Browser)",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                        for q, a in t["faqs"]
                    ]
                }
            ]
        }
        (tdir / "index.html").write_text(
            page_shell(t["title"], t["desc"], url, schema, content, depth=2),
            encoding="utf-8"
        )

    # sitemap.xml
    sm_entries = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>" for u in sitemap_urls
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm_entries}\n</urlset>\n',
        encoding="utf-8"
    )

    # robots.txt
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\nUser-agent: ChatGPT-User\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: Claude-SearchBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n\nUser-agent: Google-Extended\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8"
    )

    # llms.txt
    (ROOT / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    # README.md
    readme_tools = "\n".join(
        f"{i}. **[{t['h1']}]({BASE_URL}/tools/{t['slug']}/)** — {t['desc']}"
        for i, t in enumerate(TOOLS, 1)
    )
    (ROOT / "README.md").write_text(f"""# AWS Cloud, FinOps & LLM Developer Tools (Free Browser Suite)

100% client-side, zero-credential AWS & AI architecture utilities hosted at **{BASE_URL}/**.

## {len(TOOLS)} Live Interactive Tools
{readme_tools}

## Related TuringTec Ecosystem
- **Open-Core CLI & MCP Server:** [gabhack/aws-finops-guard](https://github.com/gabhack/aws-finops-guard)
- **AWS AI SaaS Terraform Starter (MIT):** [gabhack/aws-ai-saas-terraform-starter](https://github.com/gabhack/aws-ai-saas-terraform-starter)
- **CloudCert Lab (16 Certs / 4,220 Scenarios):** [gabhack.github.io/cloudcert-lab](https://gabhack.github.io/cloudcert-lab/)
- **Building Production MCP Servers & AI Agents (Kindle $2.99 / KU $0):** [amazon.com/dp/B0HTKF39YF](https://www.amazon.com/dp/B0HTKF39YF)
- **TuringTec Agent Studio (B2B AI Kits & ROI Calculators):** [gabhack.github.io/turingtec-agent-studio](https://gabhack.github.io/turingtec-agent-studio/)
- **Live B2B AI Employees:** [turingagentes.com](https://turingagentes.com/)
""", encoding="utf-8")

    print(f"Built {len(TOOLS)} interactive tools + home + sitemap ({len(sitemap_urls)} URLs) + robots.txt + llms.txt")

if __name__ == "__main__":
    main()
