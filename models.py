from typing import Optional
from datetime import date, datetime
from sqlmodel import Field, Relationship, SQLModel, Column, Text, BigInteger
from sqlalchemy import Numeric


class Species(SQLModel, table=True):
    __tablename__ = "species"
    
    species_id: str = Field(primary_key=True, max_length=50)
    scientific_name: Optional[str] = Field(default=None, max_length=255)
    common_name: Optional[str] = Field(default=None, max_length=255)
    kingdom: Optional[str] = Field(default=None, max_length=50)
    class_: Optional[str] = Field(default=None, max_length=50, sa_column_kwargs={"name": "class"})
    order: Optional[str] = Field(default=None, max_length=50)
    family: Optional[str] = Field(default=None, max_length=50)
    genus: Optional[str] = Field(default=None, max_length=50)
    genome_size: Optional[int] = Field(default=None, sa_column=Column(BigInteger))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    animals: list["Animal"] = Relationship(back_populates="species")
    reference_genomes: list["ReferenceGenome"] = Relationship(back_populates="species")


class Animal(SQLModel, table=True):
    __tablename__ = "animal"
    
    animal_id: str = Field(primary_key=True, max_length=36)
    species_id: str = Field(foreign_key="species.species_id", max_length=50)
    legacy_id: Optional[str] = Field(default=None, max_length=255)
    sex: Optional[str] = Field(default=None, max_length=10)
    date_of_birth: Optional[date] = Field(default=None)
    date_of_death: Optional[date] = Field(default=None)
    others: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    species: Species = Relationship(back_populates="animals")
    tissues: list["Tissue"] = Relationship(back_populates="animal")


class Tissue(SQLModel, table=True):
    __tablename__ = "tissue"
    
    tissue_id: str = Field(primary_key=True, max_length=36)
    animal_id: str = Field(foreign_key="animal.animal_id", max_length=36)
    tissue_type: Optional[str] = Field(default=None, max_length=255)
    collection_date: Optional[date] = Field(default=None)
    quality: Optional[str] = Field(default=None, max_length=50)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    animal: Animal = Relationship(back_populates="tissues")
    fibroblast_lines: list["FibroblastLine"] = Relationship(back_populates="tissue")


class FibroblastLine(SQLModel, table=True):
    __tablename__ = "fibroblast_line"
    
    fb_id: str = Field(primary_key=True, max_length=36)
    tissue_id: str = Field(foreign_key="tissue.tissue_id", max_length=36)
    tissue_at: Optional[date] = Field(default=None)
    quality: Optional[str] = Field(default=None, max_length=50)
    established_at: Optional[date] = Field(default=None)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    tissue: Tissue = Relationship(back_populates="fibroblast_lines")
    ipsc_clones: list["IPSCClone"] = Relationship(back_populates="fibroblast_line")
    samples: list["Sample"] = Relationship(back_populates="fibroblast_line")


class IPSCClone(SQLModel, table=True):
    __tablename__ = "ipsc_clone"
    
    ipsc_id: str = Field(primary_key=True, max_length=36)
    fb_id: str = Field(foreign_key="fibroblast_line.fb_id", max_length=36)
    clone_number: Optional[str] = Field(default=None, max_length=255)
    validated: Optional[bool] = Field(default=None)
    quality: Optional[str] = Field(default=None, max_length=50)
    picked_at: Optional[date] = Field(default=None)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    fibroblast_line: FibroblastLine = Relationship(back_populates="ipsc_clones")
    samples: list["Sample"] = Relationship(back_populates="ipsc_clone")


class Sample(SQLModel, table=True):
    __tablename__ = "sample"
    
    sample_id: str = Field(primary_key=True, max_length=36)
    extraction_id: Optional[str] = Field(default=None, max_length=36)
    line_id: Optional[str] = Field(default=None, foreign_key="fibroblast_line.fb_id", max_length=36)
    ipsc_id: Optional[str] = Field(default=None, foreign_key="ipsc_clone.ipsc_id", max_length=36)
    sample_type: Optional[str] = Field(default=None, max_length=255)
    message_number: Optional[int] = Field(default=None)
    intended_use: Optional[str] = Field(default=None, sa_column=Column(Text))
    ENA: Optional[str] = Field(default=None, max_length=255)
    quality: Optional[str] = Field(default=None, max_length=50)
    extra_method: Optional[str] = Field(default=None, sa_column=Column(Text))
    extraction_date: Optional[date] = Field(default=None)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    fibroblast_line: Optional[FibroblastLine] = Relationship(back_populates="samples")
    ipsc_clone: Optional[IPSCClone] = Relationship(back_populates="samples")
    experiments: list["Experiment"] = Relationship(back_populates="sample")


class Protein(SQLModel, table=True):
    __tablename__ = "protein"
    
    protein_id: str = Field(primary_key=True, max_length=36)
    gene_symbol: Optional[str] = Field(default=None, max_length=255)
    gene_id: Optional[str] = Field(default=None, max_length=255)
    uniprot_id: Optional[str] = Field(default=None, max_length=255)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    protein_seqs: list["ProteinSeq"] = Relationship(back_populates="protein")
    msa: Optional["MSA"] = Relationship(back_populates="protein", sa_relationship_kwargs={"uselist": False})
    toga_msa: Optional["TOGAMSA"] = Relationship(back_populates="protein", sa_relationship_kwargs={"uselist": False})


class ProteinSeq(SQLModel, table=True):
    __tablename__ = "protein_seq"

    seq_id: str = Field(primary_key=True, max_length=36)
    protein_id: str = Field(foreign_key="protein.protein_id", max_length=36)
    species_id: str = Field(foreign_key="species.species_id", max_length=50)
    sequence: Optional[str] = Field(default=None, sa_column=Column(Text))
    sequence_length: Optional[int] = Field(default=None)
    quality: Optional[str] = Field(default=None, max_length=50)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    protein: Protein = Relationship(back_populates="protein_seqs")


class MSA(SQLModel, table=True):
    __tablename__ = "msa"
    
    msa_id: str = Field(primary_key=True, max_length=36)
    protein_id: str = Field(foreign_key="protein.protein_id", max_length=36)
    msa_path: Optional[str] = Field(default=None, max_length=500)
    sample_type: Optional[str] = Field(default=None, max_length=255)
    num_sequences: Optional[int] = Field(default=None)
    quality_scores: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    protein: Protein = Relationship(back_populates="msa")


class TOGAMSA(SQLModel, table=True):
    __tablename__ = "toga_msa"
    
    toga_id: str = Field(primary_key=True, max_length=36)
    protein_id: str = Field(foreign_key="protein.protein_id", max_length=36)
    msa_path: Optional[str] = Field(default=None, max_length=500)
    sample_type: Optional[str] = Field(default=None, max_length=255)
    num_sequences: Optional[int] = Field(default=None)
    quality_scores: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    protein: Protein = Relationship(back_populates="toga_msa")


class ReferenceGenome(SQLModel, table=True):
    __tablename__ = "reference_genome"
    
    genome_id: str = Field(primary_key=True, max_length=36)
    species_id: str = Field(foreign_key="species.species_id", max_length=50)
    fasta_path: Optional[str] = Field(default=None, max_length=500)
    bowtie_index: Optional[str] = Field(default=None, max_length=500)
    start_index: Optional[str] = Field(default=None, max_length=500)
    genomid_gtf: Optional[str] = Field(default=None, max_length=500)
    refa_alias: Optional[str] = Field(default=None, max_length=255)
    pericenric_gtf: Optional[str] = Field(default=None, max_length=500)
    public_id: Optional[str] = Field(default=None, max_length=255)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    species: Species = Relationship(back_populates="reference_genomes")
    experiments: list["Experiment"] = Relationship(back_populates="reference_genome")


class Literature(SQLModel, table=True):
    __tablename__ = "literature"
    
    lit_id: str = Field(primary_key=True, max_length=36)
    DOI: Optional[str] = Field(default=None, max_length=255)
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)


class Experiment(SQLModel, table=True):
    __tablename__ = "experiment"
    
    exp_id: str = Field(primary_key=True, max_length=36)
    library_id: Optional[str] = Field(default=None, max_length=36)
    sample_id: str = Field(foreign_key="sample.sample_id", max_length=36)
    library_type: Optional[str] = Field(default=None, max_length=255)
    
    # LIB PREP
    seq_index: Optional[str] = Field(default=None, max_length=255)
    run_date: Optional[str] = Field(default=None, max_length=255)
    prep_batch: Optional[str] = Field(default=None, max_length=255)
    prep_date: Optional[date] = Field(default=None)
    
    # SEQUENCING
    crag_id: Optional[str] = Field(default=None, max_length=255)
    trnq_project: Optional[str] = Field(default=None, max_length=255)
    db_sample: Optional[str] = Field(default=None, sa_column=Column(Text))
    fastq: Optional[str] = Field(default=None, max_length=500)
    read_length: Optional[int] = Field(default=None)
    realized_reads: Optional[int] = Field(default=None, sa_column=Column(BigInteger))
    derived_exp: Optional[int] = Field(default=None)
    submission_data: Optional[str] = Field(default=None, sa_column=Column(Text))
    
    # RAW DATA
    sequencing_date: Optional[date] = Field(default=None)
    base_path: Optional[str] = Field(default=None, max_length=500)
    sequenced_info: Optional[str] = Field(default=None, sa_column=Column(Text))
    reads: Optional[int] = Field(default=None, sa_column=Column(BigInteger))
    raw_bases_gb: Optional[float] = Field(default=None, sa_column=Column(Numeric))
    
    # QC PIPELINE
    pipeline_name: Optional[str] = Field(default=None, max_length=255)
    pipeline_ver: Optional[str] = Field(default=None, max_length=255)
    qc_results: Optional[str] = Field(default=None, sa_column=Column(Text))
    QC_notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    quality_id: Optional[str] = Field(default=None, max_length=36)
    
    # PIPELINE
    ref_genome_id: Optional[str] = Field(default=None, foreign_key="reference_genome.genome_id", max_length=36)
    
    # METADATA
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)

    sample: Sample = Relationship(back_populates="experiments")
    reference_genome: Optional[ReferenceGenome] = Relationship(back_populates="experiments")

