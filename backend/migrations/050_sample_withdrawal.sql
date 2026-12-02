ALTER TABLE approved_grain_cells
    ADD COLUMN withdrawn_at timestamptz,
    ADD COLUMN withdrawn_by bigint REFERENCES users(id);
ALTER TABLE rubbing_rounds
    ADD COLUMN voided_at timestamptz,
    ADD COLUMN void_reason text;
CREATE TABLE rubbing_round_samples (
    round_id bigint NOT NULL REFERENCES rubbing_rounds(id),
    sample_id bigint NOT NULL REFERENCES approved_grain_cells(id),
    PRIMARY KEY (round_id, sample_id)
);
ALTER TABLE rubbing_patch_slips DROP CONSTRAINT rubbing_patch_slips_state_check;
ALTER TABLE rubbing_patch_slips ADD CONSTRAINT rubbing_patch_slips_state_check
    CHECK (state IN ('pending','reprinted','closed'));
ALTER TABLE rubbing_patch_slips DROP CONSTRAINT rubbing_patch_slips_check;
ALTER TABLE rubbing_patch_slips ADD CONSTRAINT rubbing_patch_slips_check
    CHECK ((state='reprinted') = (replacement_round IS NOT NULL));
