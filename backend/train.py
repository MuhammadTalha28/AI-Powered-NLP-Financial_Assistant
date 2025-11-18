import os
import json
import torch
from torch.utils.data import Dataset
from transformers import (
    T5Tokenizer,
    T5ForConditionalGeneration,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    DataCollatorForSeq2Seq,
    set_seed
)

# === Configuration ===
MODEL_NAME = "google/flan-t5-base"  # Optional: switch to "google/flan-t5-small" for faster training
DATA_PATH = os.path.join("data", "data.json")
MAX_SOURCE_LENGTH = 128
MAX_TARGET_LENGTH = 64
EPOCHS = 10
BATCH_SIZE = 4
SEED = 42

# === Set Seed ===
set_seed(SEED)

class QADataset(Dataset):
    def __init__(self, tokenizer, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.qa_pairs = data["qa_pairs"]
        
        self.tokenizer = tokenizer
        self.qa_list = [(k, v) for k, v in self.qa_pairs.items()]

    def __len__(self):
        return len(self.qa_list)

    def __getitem__(self, idx):
        question, answer = self.qa_list[idx]
        
        input_text = f"Answer the question: {question}"
        target_text = answer

        inputs = self.tokenizer(
            input_text,
            max_length=MAX_SOURCE_LENGTH,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )
        targets = self.tokenizer(
            target_text,
            max_length=MAX_TARGET_LENGTH,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )

        return {
            "input_ids": inputs.input_ids.squeeze(),
            "attention_mask": inputs.attention_mask.squeeze(),
            "labels": targets.input_ids.squeeze()
        }

def main():
    tokenizer = T5Tokenizer.from_pretrained(MODEL_NAME)
    model = T5ForConditionalGeneration.from_pretrained(MODEL_NAME)

    train_dataset = QADataset(tokenizer, DATA_PATH)
    data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

    training_args = Seq2SeqTrainingArguments(
        output_dir="./flan_t5_qa_model",
        num_train_epochs=EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        learning_rate=3e-5,
        warmup_steps=100,
        save_steps=500,
        logging_steps=1,  # Log every step for better visibility
        save_total_limit=2,
        predict_with_generate=True,
        report_to="none",
        fp16=False,  # Change to True if you have a compatible GPU (e.g. RTX 20xx or newer)
        dataloader_num_workers=4,  # Faster batch loading
    )

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        tokenizer=tokenizer,
        data_collator=data_collator,
    )

    print("🚀 Training started with FLAN-T5...")
    trainer.train()
    model.save_pretrained("./flan_t5_qa_model")
    tokenizer.save_pretrained("./flan_t5_qa_model")
    print("✅ FLAN-T5 model trained and saved successfully.")

if __name__ == "__main__":
    main()
