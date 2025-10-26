import { Entity, PrimaryGeneratedColumn, Column } from "typeorm";
import { IsEmail, IsNotEmpty } from "class-validator";

@Entity()
export class User {
    @PrimaryGeneratedColumn()
    id: number;

    @Column({ unique: true })
    @IsEmail({}, { message: 'Invalid email format' }) // Added custom error message for email validation
    @IsNotEmpty()
    email: string;

    @Column()
    @IsNotEmpty()
    name: string;
}