export interface MajorSummary {
  id: string;
  school_name: string;
  major_name: string;
  region?: string;
  field?: string;
  degree?: string;
  years?: number;
  day_night?: string;
}

export interface MajorDetail extends MajorSummary {
  features?: string;
  related_jobs: string[];
}
