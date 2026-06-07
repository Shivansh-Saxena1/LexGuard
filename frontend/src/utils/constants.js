export const RISK_LEVELS = {
  CRITICAL: {
    label: 'Critical',
    color: '#dc2626',
    bgClass: 'bg-risk-critical',
    textClass: 'text-risk-critical',
    borderClass: 'border-risk-critical',
    bgLightClass: 'bg-risk-critical/10',
    glowClass: 'risk-glow-critical',
    priority: 5,
  },
  HIGH: {
    label: 'High',
    color: '#ea580c',
    bgClass: 'bg-risk-high',
    textClass: 'text-risk-high',
    borderClass: 'border-risk-high',
    bgLightClass: 'bg-risk-high/10',
    glowClass: 'risk-glow-high',
    priority: 4,
  },
  MEDIUM: {
    label: 'Medium',
    color: '#eab308',
    bgClass: 'bg-risk-medium',
    textClass: 'text-risk-medium',
    borderClass: 'border-risk-medium',
    bgLightClass: 'bg-risk-medium/10',
    glowClass: 'risk-glow-medium',
    priority: 3,
  },
  LOW: {
    label: 'Low',
    color: '#16a34a',
    bgClass: 'bg-risk-low',
    textClass: 'text-risk-low',
    borderClass: 'border-risk-low',
    bgLightClass: 'bg-risk-low/10',
    glowClass: 'risk-glow-low',
    priority: 2,
  },
  MISSING: {
    label: 'Missing',
    color: '#7c3aed',
    bgClass: 'bg-risk-missing',
    textClass: 'text-risk-missing',
    borderClass: 'border-risk-missing',
    bgLightClass: 'bg-risk-missing/10',
    glowClass: 'risk-glow-missing',
    priority: 1,
  },
};

export const CONTRACT_TYPES = {
  employment: {
    label: 'Employment Agreement',
    icon: 'Briefcase',
    description: 'Job offers, service agreements, appointment letters',
  },
  rental: {
    label: 'Rental / Lease Agreement',
    icon: 'Home',
    description: 'Property rent, commercial lease, leave & license',
  },
  nda: {
    label: 'Non-Disclosure Agreement',
    icon: 'Lock',
    description: 'Confidentiality agreements, NDAs',
  },
  service: {
    label: 'Service Agreement',
    icon: 'FileText',
    description: 'Freelance, vendor, consulting contracts',
  },
  sale: {
    label: 'Sale / Purchase Agreement',
    icon: 'ShoppingCart',
    description: 'Property sale, goods purchase, asset transfer',
  },
  partnership: {
    label: 'Partnership Agreement',
    icon: 'Users',
    description: 'Business partnership, JV agreements',
  },
  loan: {
    label: 'Loan Agreement',
    icon: 'Banknote',
    description: 'Personal loan, business loan, mortgage',
  },
  power_of_attorney: {
    label: 'Power of Attorney',
    icon: 'Shield',
    description: 'General or special power of attorney',
  },
  other: {
    label: 'Other Contract',
    icon: 'File',
    description: 'Any other type of legal contract',
  },
};

export const CLAUSE_CATEGORIES = {
  jurisdiction: {
    label: 'Jurisdiction',
    description: 'Governing law and dispute resolution jurisdiction',
    criticalIfMissing: true,
    icon: 'MapPin',
  },
  method: {
    label: 'Method Clause',
    description: 'Method of performance and execution details',
    criticalIfMissing: true,
    icon: 'ListChecks',
  },
  termination: {
    label: 'Termination',
    description: 'Termination conditions and notice periods',
    criticalIfMissing: false,
    icon: 'XCircle',
  },
  payment: {
    label: 'Payment Terms',
    description: 'Payment schedule, amounts, and penalties',
    criticalIfMissing: false,
    icon: 'IndianRupee',
  },
  liability: {
    label: 'Liability',
    description: 'Liability limitations and indemnification',
    criticalIfMissing: false,
    icon: 'AlertTriangle',
  },
  confidentiality: {
    label: 'Confidentiality',
    description: 'Confidentiality and non-disclosure terms',
    criticalIfMissing: false,
    icon: 'EyeOff',
  },
  intellectual_property: {
    label: 'Intellectual Property',
    description: 'IP ownership and licensing terms',
    criticalIfMissing: false,
    icon: 'Lightbulb',
  },
  force_majeure: {
    label: 'Force Majeure',
    description: 'Unforeseeable circumstances clauses',
    criticalIfMissing: false,
    icon: 'CloudLightning',
  },
  dispute_resolution: {
    label: 'Dispute Resolution',
    description: 'Arbitration and dispute handling process',
    criticalIfMissing: false,
    icon: 'Scale',
  },
  warranty: {
    label: 'Warranty',
    description: 'Warranties and representations',
    criticalIfMissing: false,
    icon: 'ShieldCheck',
  },
  assignment: {
    label: 'Assignment',
    description: 'Transfer and assignment of rights',
    criticalIfMissing: false,
    icon: 'ArrowRightLeft',
  },
  severability: {
    label: 'Severability',
    description: 'Severability of provisions',
    criticalIfMissing: false,
    icon: 'Scissors',
  },
  amendment: {
    label: 'Amendment',
    description: 'Amendment and modification terms',
    criticalIfMissing: false,
    icon: 'PenLine',
  },
  notice: {
    label: 'Notice',
    description: 'Notice requirements and communication',
    criticalIfMissing: false,
    icon: 'Bell',
  },
  general: {
    label: 'General',
    description: 'General and miscellaneous provisions',
    criticalIfMissing: false,
    icon: 'FileText',
  },
};

export const INDIAN_LAWS = {
  'Indian Contract Act, 1872': 'Governs all contracts in India',
  'Industrial Employment (Standing Orders) Act, 1946': 'Employment terms and conditions',
  'Payment of Wages Act, 1936': 'Payment of wages to employees',
  'Transfer of Property Act, 1882': 'Property transfer and rental agreements',
  'Specific Relief Act, 1963': 'Specific performance and injunctions',
  'Arbitration and Conciliation Act, 1996': 'Arbitration of disputes',
  'Indian Penal Code, 1860': 'Criminal liability provisions',
  'Negotiable Instruments Act, 1881': 'Cheque and payment disputes',
  'Consumer Protection Act, 2019': 'Consumer rights and remedies',
  'Information Technology Act, 2000': 'Digital contracts and data protection',
  'Real Estate (Regulation and Development) Act, 2016': 'RERA for real estate contracts',
  'Code of Civil Procedure, 1908': 'Civil dispute procedures',
  'Companies Act, 2013': 'Corporate contracts and partnerships',
  'Goods and Services Tax Act, 2017': 'GST applicability in contracts',
  'Employees Provident Fund Act, 1952': 'PF obligations in employment',
  'Maternity Benefit Act, 1961': 'Maternity rights in employment',
  'Sexual Harassment of Women at Workplace Act, 2013': 'POSH compliance',
};

export const ANALYSIS_STEPS = [
  { id: 'extracting', label: 'Extracting text', description: 'Reading and extracting text from your document...' },
  { id: 'segmenting', label: 'Segmenting clauses', description: 'Identifying individual clauses and sections...' },
  { id: 'detecting', label: 'Detecting contract type', description: 'Determining the type of contract...' },
  { id: 'analyzing', label: 'Analyzing risk', description: 'Evaluating each clause for potential risks...' },
  { id: 'missing', label: 'Detecting missing clauses', description: 'Checking for important missing provisions...' },
  { id: 'redlining', label: 'Generating redlines', description: 'Creating suggested improvements for risky clauses...' },
  { id: 'preparing', label: 'Preparing results', description: 'Compiling your complete analysis report...' },
];

export const ACCEPTED_FILE_TYPES = {
  'application/pdf': ['.pdf'],
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
  'text/plain': ['.txt'],
};

export const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB

export const SAMPLE_CONTRACTS = [
  {
    id: 'sample-employment',
    name: 'Employment Agreement (Sample)',
    type: 'employment',
    description: 'A typical employment agreement with missing jurisdiction clause',
    riskPreview: 'HIGH',
  },
  {
    id: 'sample-rental',
    name: 'Rental Agreement (Sample)',
    type: 'rental',
    description: 'A rental agreement with one-sided termination terms',
    riskPreview: 'MEDIUM',
  },
  {
    id: 'sample-nda',
    name: 'NDA (Sample)',
    type: 'nda',
    description: 'A non-disclosure agreement with broad confidentiality scope',
    riskPreview: 'MEDIUM',
  },
  {
    id: 'sample-service',
    name: 'Service Agreement (Sample)',
    type: 'service',
    description: 'A freelance service contract with no dispute resolution clause',
    riskPreview: 'HIGH',
  },
];

export function getRiskLevel(riskScore) {
  if (riskScore >= 80) return RISK_LEVELS.CRITICAL;
  if (riskScore >= 60) return RISK_LEVELS.HIGH;
  if (riskScore >= 40) return RISK_LEVELS.MEDIUM;
  return RISK_LEVELS.LOW;
}

export function getRiskLevelKey(riskScore) {
  if (riskScore >= 80) return 'CRITICAL';
  if (riskScore >= 60) return 'HIGH';
  if (riskScore >= 40) return 'MEDIUM';
  return 'LOW';
}

export function getScoreColor(score) {
  if (score >= 80) return '#dc2626';
  if (score >= 60) return '#ea580c';
  if (score >= 40) return '#eab308';
  return '#16a34a';
}

export function getScoreLabel(score) {
  if (score >= 80) return 'Critical Risk';
  if (score >= 60) return 'High Risk';
  if (score >= 40) return 'Medium Risk';
  return 'Low Risk';
}

export function formatFileSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}
