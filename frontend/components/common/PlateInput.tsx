import { cn, formatVehicleNumber } from '@/lib/utils';

type Props = Omit<React.ComponentProps<'input'>, 'value' | 'onChange'> & {
  value: string;
  onValueChange: (value: string) => void;
  small?: boolean;
};

/** A registration number field that looks like the plate it asks for. */
export default function PlateInput({ value, onValueChange, small = false, className, ...props }: Props) {
  return (
    <span
      translate="no"
      className={cn(
        'flex w-full min-w-0 items-stretch overflow-hidden bg-plate focus-within:outline focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-hot',
        small ? 'h-full rounded-full pl-2' : 'h-[4.5rem] rounded-xl',
        className
      )}
    >
      <span aria-hidden="true" className="flex w-11 shrink-0 items-end justify-center pb-2 font-plate text-sm text-[#1f3f8f]">
        IND
      </span>
      <input
        type="text"
        autoComplete="off"
        autoCapitalize="characters"
        spellCheck={false}
        placeholder="MH02AB1234"
        value={value}
        onChange={(event) => onValueChange(formatVehicleNumber(event.target.value))}
        className={cn('w-full min-w-0 bg-transparent font-plate uppercase tracking-[0.06em] text-black outline-none placeholder:text-[#6d6d68]', small ? 'pr-2 text-[1.15rem] sm:text-[1.6rem]' : 'pr-4 text-[2.1rem]')}
        {...props}
      />
    </span>
  );
}
